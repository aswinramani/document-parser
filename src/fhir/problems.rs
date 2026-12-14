use super::condition::Condition;
use super::mapping::{clinical_status_from_act_status, code_to_codeable_concept, hl7_time_to_fhir};
use crate::utils::clinical_sections::{ActBody, ClinicalStatement, Entry, Observation, Section};
use crate::utils::common_structs::{TimePoint, ValueContent};

// Step 1 of condition_from_entry: reach the act's body.
// Everything is borrowed, so the result points into `entry` and nothing is copied.
// `match` (not `if let`) is deliberate: when someone adds a second
// ClinicalStatement variant, this stops compiling and forces a decision.
fn act_body(entry: &Entry) -> Option<&ActBody> {
    match entry.clinical_statement.as_ref()? {
        ClinicalStatement::EntryAct(act) => act.act_body.as_ref(),
    }
}

// Step 2: the problem observation is the entry relationship typed SUBJ.
// If there are several, the first one wins (decided with the owner, 2026-12-14).
// `find` stops at the first match and yields a reference, so nothing is cloned.
// `and_then` flattens the Option<&EntryRelationship> -> Option<&Observation>.
fn problem_observation(act: &ActBody) -> Option<&Observation> {
    act.entry_relationships
        .iter()
        .find(|relationship| relationship.type_code.as_deref() == Some("SUBJ"))
        .and_then(|relationship| relationship.observation.as_ref())
}

// Step 3: one Problem Concern Act entry becomes one FHIR R4 Condition.
// - clinicalStatus: the ACT's statusCode (not the observation's, which is
//   "completed" even for an active problem).
// - code: the observation's coded value.
// - onsetDateTime: the observation's effectiveTime.low (biological onset), not
//   the act's effectiveTime, which is when the concern was authored.
// No usable code means no Condition (decided with the owner, 2026-12-14);
// a missing status or onset only leaves that field out.
// `?` returns None early; `.as_deref()` and `.as_ref()` keep everything borrowed.
pub fn condition_from_entry(entry: &Entry) -> Option<Condition> {
    let body = act_body(entry)?;
    let observation = problem_observation(body)?;

    let code = match observation.value.as_ref()?.content.as_ref()? {
        ValueContent::Coded(code) => code_to_codeable_concept(code)?,
        ValueContent::Quantity(_) => return None,
    };

    let clinical_status = body
        .status_code
        .as_deref()
        .and_then(clinical_status_from_act_status);

    let onset_date_time = match observation.effective_time.as_ref().and_then(|t| t.low.as_ref()) {
        Some(TimePoint::Value(value)) => hl7_time_to_fhir(value),
        _ => None,
    };

    Some(Condition {
        resource_type: "Condition",
        clinical_status,
        code: Some(code),
        onset_date_time,
    })
}

// Step 4: every entry that yields a Condition, in document order.
// `filter_map` is map + drop the Nones in one pass; `collect` builds the Vec.
// Entries that cannot become a Condition are skipped, not reported.
pub fn conditions_from_section(section: &Section) -> Vec<Condition> {
    section.entries.iter().filter_map(condition_from_entry).collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::parser::problem_section;
    use crate::utils::clinical_sections::{EntryAct, EntryRelationship, Value};
    use crate::utils::common_structs::{BaseIdentifier, Code};

    #[test]
    fn act_body_is_found_in_the_active_problem_fixture() {
        let section = problem_section("sample-documents/problems/activeProblem.xml").unwrap();

        let body = act_body(&section.entries[0]).expect("first entry has an act body");

        assert_eq!(body.status_code.as_deref(), Some("active"));
    }

    #[test]
    fn entry_without_a_clinical_statement_has_no_act_body() {
        let entry = Entry { clinical_statement: None };

        assert!(act_body(&entry).is_none());
    }

    fn relationship(type_code: &str, observation: Option<Observation>) -> EntryRelationship {
        EntryRelationship {
            type_code: Some(type_code.to_string()),
            inversion_ind: None,
            observation,
            act: None,
        }
    }

    fn observation(id_root: &str) -> Observation {
        Observation {
            class_code: None,
            mood_code: None,
            template_ids: vec![],
            id: Some(BaseIdentifier { root: Some(id_root.to_string()), extension: None }),
            code: None,
            status_code: None,
            text: None,
            effective_time: None,
            value: None,
            author: None,
            entry_relationships: vec![],
        }
    }

    fn act_with(entry_relationships: Vec<EntryRelationship>) -> ActBody {
        ActBody {
            template_ids: vec![],
            id: None,
            code: None,
            status_code: None,
            effective_time: None,
            entry_relationships,
        }
    }

    #[test]
    fn problem_observation_is_found_in_the_active_problem_fixture() {
        let section = problem_section("sample-documents/problems/activeProblem.xml").unwrap();
        let body = act_body(&section.entries[0]).unwrap();

        let found = problem_observation(body).expect("fixture has a SUBJ observation");

        assert!(found.value.is_some());
    }

    #[test]
    fn act_without_a_subj_relationship_has_no_problem_observation() {
        let act = act_with(vec![relationship("REFR", Some(observation("other")))]);

        assert!(problem_observation(&act).is_none());
    }

    #[test]
    fn act_with_no_relationships_has_no_problem_observation() {
        assert!(problem_observation(&act_with(vec![])).is_none());
    }

    #[test]
    fn the_first_subj_relationship_wins() {
        let act = act_with(vec![
            relationship("REFR", Some(observation("not-this"))),
            relationship("SUBJ", Some(observation("first"))),
            relationship("SUBJ", Some(observation("second"))),
        ]);

        let found = problem_observation(&act).unwrap();

        assert_eq!(found.id.as_ref().unwrap().root.as_deref(), Some("first"));
    }

    #[test]
    fn condition_from_entry_matches_the_active_problem_fixture() {
        let section = problem_section("sample-documents/problems/activeProblem.xml").unwrap();
        let raw = std::fs::read_to_string("sample-documents/fhir/activeProblem.conditions.json").unwrap();
        let expected: serde_json::Value = serde_json::from_str(&raw).unwrap();

        let condition = condition_from_entry(&section.entries[0]).unwrap();

        assert_eq!(serde_json::to_value(&condition).unwrap(), expected[0]);
    }

    #[test]
    fn entry_without_a_clinical_statement_gives_no_condition() {
        assert!(condition_from_entry(&Entry { clinical_statement: None }).is_none());
    }

    #[test]
    fn observation_without_a_value_gives_no_condition() {
        let entry = entry_with(Some("active"), observation("no-value"));

        assert!(condition_from_entry(&entry).is_none());
    }

    #[test]
    fn missing_status_and_onset_only_leave_those_fields_out() {
        let mut obs = observation("coded");
        obs.value = Some(Value {
            content: Some(ValueContent::Coded(Code {
                code: Some("385093006".to_string()),
                display_name: None,
                code_system: Some("2.16.840.1.113883.6.96".to_string()),
                code_system_name: None,
                null_flavor: None,
                xsi_type: None,
                translations: vec![],
            })),
            original_text: None,
        });
        let entry = entry_with(None, obs);

        let condition = condition_from_entry(&entry).unwrap();

        assert!(condition.clinical_status.is_none());
        assert!(condition.onset_date_time.is_none());
        assert!(condition.code.is_some());
    }

    fn entry_with(status: Option<&str>, observation: Observation) -> Entry {
        let mut act = act_with(vec![relationship("SUBJ", Some(observation))]);
        act.status_code = status.map(str::to_string);
        Entry {
            clinical_statement: Some(ClinicalStatement::EntryAct(EntryAct {
                class_code: None,
                mood_code: None,
                act_body: Some(act),
            })),
        }
    }
}
