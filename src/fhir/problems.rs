use super::condition::Condition;
use super::mapping::{
    clinical_status_from_act_status, code_to_codeable_concept, hl7_time_to_fhir,
    inactive_clinical_status,
};
use crate::utils::clinical_sections::{ActBody, ClinicalStatement, Entry, Observation, Section};
use crate::utils::common_structs::{TimePoint, ValueContent};

// Reach the act's body. Everything is borrowed, so the result points into
// `entry` and nothing is copied. `match` (not `if let`) is deliberate: when
// someone adds a second ClinicalStatement variant, this stops compiling and
// forces a decision.
fn act_body(entry: &Entry) -> Option<&ActBody> {
    match entry.clinical_statement.as_ref()? {
        ClinicalStatement::EntryAct(act) => act.act_body.as_ref(),
    }
}

// A concern act can track several problems: every entry relationship typed
// SUBJ that holds an observation is one problem, in document order. Other
// relationships (REFR, COMP, ...) and SUBJ relationships without an
// observation are skipped. Only the act's own relationships are scanned;
// relationships nested inside an observation (age at onset, problem status)
// are not problems.
// Returning `impl Iterator` hands back the lazy chain without allocating a Vec.
fn problem_observations(act: &ActBody) -> impl Iterator<Item = &Observation> {
    act.entry_relationships
        .iter()
        .filter(|relationship| relationship.type_code.as_deref() == Some("SUBJ"))
        .filter_map(|relationship| relationship.observation.as_ref())
}

// The observation's end date: a value, or a null flavor of UNK ("ended, date
// unknown"). Any other null flavor (for example NA) and a bare <high/> mean
// there is no known end.
fn has_ended(observation: &Observation) -> bool {
    match observation.effective_time.as_ref().and_then(|t| t.high.as_ref()) {
        Some(TimePoint::Value(_)) => true,
        Some(TimePoint::NullFlavor(flavor)) => flavor == "UNK",
        Some(TimePoint::Unspecified) | None => false,
    }
}

fn time_to_fhir(time: Option<&TimePoint>) -> Option<String> {
    match time {
        Some(TimePoint::Value(value)) => hl7_time_to_fhir(value),
        _ => None,
    }
}

// One problem observation becomes one FHIR R4 Condition. Everything that can
// be filled is filled; nothing is invented.
// - clinicalStatus: the act's statusCode (the observation's own is "completed"
//   even for an active problem). If the observation has an end date it becomes
//   inactive instead, because R4 con-4 forbids an active Condition with an
//   abatement and the C-CDA on FHIR guide lets the observation win.
// - code: the observation's coded value. It may be text only; that is valid R4.
// - onsetDateTime: the observation's effectiveTime.low (biological onset), not
//   the act's effectiveTime, which is when the concern was authored.
// - abatementDateTime: the observation's effectiveTime.high.
// Returns None when the observation itself gives no code, no onset and no
// abatement. The status alone does not count: it comes from the act and is
// shared, so a Condition with only a status identifies no problem.
fn condition_from_observation(body: &ActBody, observation: &Observation) -> Option<Condition> {
    let code = match observation.value.as_ref().and_then(|v| v.content.as_ref()) {
        Some(ValueContent::Coded(code)) => code_to_codeable_concept(code),
        Some(ValueContent::Quantity(_)) | None => None,
    };

    let clinical_status = if has_ended(observation) {
        Some(inactive_clinical_status())
    } else {
        body.status_code
            .as_deref()
            .and_then(clinical_status_from_act_status)
    };

    let times = observation.effective_time.as_ref();
    let onset_date_time = time_to_fhir(times.and_then(|t| t.low.as_ref()));
    let abatement_date_time = time_to_fhir(times.and_then(|t| t.high.as_ref()));

    if code.is_none() && onset_date_time.is_none() && abatement_date_time.is_none() {
        return None;
    }
    Some(Condition {
        resource_type: "Condition",
        clinical_status,
        code,
        onset_date_time,
        abatement_date_time,
    })
}

// All Conditions of one entry, one per problem observation, in document order.
// An entry that is not a concern act, or has no problem observation, gives an
// empty Vec. The act status is shared by all of its problems.
pub fn conditions_from_entry(entry: &Entry) -> Vec<Condition> {
    let Some(body) = act_body(entry) else {
        return Vec::new();
    };
    problem_observations(body)
        .filter_map(|observation| condition_from_observation(body, observation))
        .collect()
}

// Every Condition of the section, in document order. `flat_map` joins the
// per-entry Vecs into one list. Entries that give nothing are skipped, not
// reported.
pub fn conditions_from_section(section: &Section) -> Vec<Condition> {
    section.entries.iter().flat_map(conditions_from_entry).collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::parser::problem_section;
    use crate::utils::clinical_sections::{EntryAct, EntryRelationship, Value};
    use crate::utils::common_structs::{BaseIdentifier, Code, EffectiveTime};

    // ---- builders ----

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

    fn coded(code: Option<&str>, display: Option<&str>, null_flavor: Option<&str>) -> Value {
        Value {
            content: Some(ValueContent::Coded(Code {
                code: code.map(str::to_string),
                display_name: display.map(str::to_string),
                code_system: Some("2.16.840.1.113883.6.96".to_string()),
                code_system_name: None,
                null_flavor: null_flavor.map(str::to_string),
                xsi_type: None,
                translations: vec![],
            })),
            original_text: None,
        }
    }

    fn snomed(code: &str, display: &str) -> Observation {
        let mut obs = observation(code);
        obs.value = Some(coded(Some(code), Some(display), None));
        obs
    }

    fn with_times(mut obs: Observation, low: Option<TimePoint>, high: Option<TimePoint>) -> Observation {
        obs.effective_time = Some(EffectiveTime { low, high, null_flavor: None, value: None });
        obs
    }

    fn value(text: &str) -> TimePoint {
        TimePoint::Value(text.to_string())
    }

    fn act_with(status: Option<&str>, observations: Vec<Observation>) -> ActBody {
        ActBody {
            template_ids: vec![],
            id: None,
            code: None,
            status_code: status.map(str::to_string),
            effective_time: None,
            entry_relationships: observations
                .into_iter()
                .map(|obs| relationship("SUBJ", Some(obs)))
                .collect(),
        }
    }

    fn entry_from(act: ActBody) -> Entry {
        Entry {
            clinical_statement: Some(ClinicalStatement::EntryAct(EntryAct {
                class_code: None,
                mood_code: None,
                act_body: Some(act),
            })),
        }
    }

    fn convert(status: Option<&str>, observations: Vec<Observation>) -> Vec<Condition> {
        conditions_from_entry(&entry_from(act_with(status, observations)))
    }

    fn status_code_of(condition: &Condition) -> Option<&str> {
        condition.clinical_status.as_ref()?.coding.first()?.code.as_deref()
    }

    // ---- act_body ----

    #[test]
    fn act_body_is_found_in_the_active_problem_fixture() {
        let section = problem_section("sample-documents/problems/activeProblem.xml").unwrap();

        let body = act_body(&section.entries[0]).expect("first entry has an act body");

        assert_eq!(body.status_code.as_deref(), Some("active"));
    }

    #[test]
    fn entry_without_a_clinical_statement_has_no_act_body() {
        assert!(act_body(&Entry { clinical_statement: None }).is_none());
    }

    // ---- problem_observations ----

    #[test]
    fn problem_observations_find_the_fixture_observation() {
        let section = problem_section("sample-documents/problems/activeProblem.xml").unwrap();
        let body = act_body(&section.entries[0]).unwrap();

        let found: Vec<_> = problem_observations(body).collect();

        assert_eq!(found.len(), 1);
        assert!(found[0].value.is_some());
    }

    #[test]
    fn only_subj_relationships_count_and_all_of_them_do_in_order() {
        let mut act = act_with(None, vec![]);
        act.entry_relationships = vec![
            relationship("REFR", Some(observation("not-this"))),
            relationship("SUBJ", Some(observation("first"))),
            relationship("SUBJ", None),
            relationship("SUBJ", Some(observation("second"))),
        ];

        let ids: Vec<_> = problem_observations(&act)
            .map(|o| o.id.as_ref().unwrap().root.as_deref().unwrap())
            .collect();

        assert_eq!(ids, ["first", "second"]);
    }

    #[test]
    fn act_with_no_relationships_has_no_problem_observations() {
        assert_eq!(problem_observations(&act_with(None, vec![])).count(), 0);
    }

    // ---- conditions_from_entry ----

    #[test]
    fn entry_without_a_clinical_statement_gives_no_conditions() {
        assert!(conditions_from_entry(&Entry { clinical_statement: None }).is_empty());
    }

    #[test]
    fn two_problems_in_one_concern_give_two_conditions_sharing_the_act_status() {
        let conditions = convert(
            Some("active"),
            vec![snomed("385093006", "Pneumonia"), snomed("195967001", "Asthma")],
        );

        assert_eq!(conditions.len(), 2);
        let texts: Vec<_> = conditions
            .iter()
            .map(|c| c.code.as_ref().unwrap().text.as_deref().unwrap())
            .collect();
        assert_eq!(texts, ["Pneumonia", "Asthma"]);
        assert!(conditions.iter().all(|c| status_code_of(c) == Some("active")));
    }

    #[test]
    fn a_text_only_code_still_gives_a_condition() {
        let mut obs = observation("text-only");
        obs.value = Some(coded(None, Some("Pneumonia"), Some("UNK")));

        let conditions = convert(Some("active"), vec![obs]);

        let code = conditions[0].code.as_ref().unwrap();
        assert!(code.coding.is_empty());
        assert_eq!(code.text.as_deref(), Some("Pneumonia"));
    }

    #[test]
    fn a_quantity_value_gives_no_code_but_keeps_the_rest() {
        let mut obs = observation("quantity");
        obs.value = Some(Value {
            content: Some(ValueContent::Quantity(crate::utils::common_structs::PhysicalQuantity {
                value: Some("57".to_string()),
                unit: Some("a".to_string()),
            })),
            original_text: None,
        });

        let obs = with_times(obs, Some(value("20140227")), None);

        let conditions = convert(Some("active"), vec![obs]);

        assert_eq!(conditions.len(), 1);
        assert!(conditions[0].code.is_none());
        assert_eq!(conditions[0].onset_date_time.as_deref(), Some("2014-02-27"));
        assert_eq!(status_code_of(&conditions[0]), Some("active"));
    }

    #[test]
    fn an_observation_with_nothing_to_say_is_skipped() {
        assert!(convert(None, vec![observation("empty")]).is_empty());
    }

    // The act status is shared, so on its own it identifies no problem.
    #[test]
    fn an_act_status_alone_does_not_make_a_condition() {
        assert!(convert(Some("active"), vec![observation("empty")]).is_empty());
    }

    #[test]
    fn an_unknown_act_status_leaves_the_status_out_but_keeps_the_condition() {
        let conditions = convert(Some("cancelled"), vec![snomed("385093006", "Pneumonia")]);

        assert_eq!(conditions.len(), 1);
        assert!(conditions[0].clinical_status.is_none());
    }

    #[test]
    fn onset_and_abatement_come_from_the_observation_not_the_act() {
        let obs = with_times(
            snomed("385093006", "Pneumonia"),
            Some(value("20140227")),
            Some(value("20140405235959-0500")),
        );

        let conditions = convert(Some("completed"), vec![obs]);

        assert_eq!(conditions[0].onset_date_time.as_deref(), Some("2014-02-27"));
        assert_eq!(
            conditions[0].abatement_date_time.as_deref(),
            Some("2014-04-05T23:59:59-05:00")
        );
        assert_eq!(status_code_of(&conditions[0]), Some("inactive"));
    }

    // con-4: an end date means the status must be inactive, resolved or remission.
    #[test]
    fn an_end_date_overrides_an_active_act_status_with_inactive() {
        let obs = with_times(
            snomed("385093006", "Pneumonia"),
            Some(value("20140227")),
            Some(value("20140405")),
        );

        let conditions = convert(Some("active"), vec![obs]);

        assert_eq!(status_code_of(&conditions[0]), Some("inactive"));
        assert_eq!(conditions[0].abatement_date_time.as_deref(), Some("2014-04-05"));
    }

    #[test]
    fn an_end_date_with_no_act_status_still_gives_inactive() {
        let obs = with_times(snomed("385093006", "Pneumonia"), None, Some(value("20140405")));

        let conditions = convert(None, vec![obs]);

        assert_eq!(status_code_of(&conditions[0]), Some("inactive"));
    }

    #[test]
    fn an_unknown_end_date_means_inactive_without_an_abatement() {
        let obs = with_times(
            snomed("385093006", "Pneumonia"),
            Some(value("20140227")),
            Some(TimePoint::NullFlavor("UNK".to_string())),
        );

        let conditions = convert(Some("active"), vec![obs]);

        assert_eq!(status_code_of(&conditions[0]), Some("inactive"));
        assert!(conditions[0].abatement_date_time.is_none());
    }

    #[test]
    fn a_not_applicable_or_bare_high_does_not_end_the_problem() {
        for high in [TimePoint::NullFlavor("NA".to_string()), TimePoint::Unspecified] {
            let obs = with_times(snomed("385093006", "Pneumonia"), None, Some(high));

            let conditions = convert(Some("active"), vec![obs]);

            assert_eq!(status_code_of(&conditions[0]), Some("active"));
            assert!(conditions[0].abatement_date_time.is_none());
        }
    }

    // The date cannot be converted, but the problem still ended.
    #[test]
    fn an_end_date_that_cannot_be_converted_still_means_inactive() {
        let obs = with_times(snomed("385093006", "Pneumonia"), None, Some(value("20140230")));

        let conditions = convert(Some("active"), vec![obs]);

        assert_eq!(status_code_of(&conditions[0]), Some("inactive"));
        assert!(conditions[0].abatement_date_time.is_none());
    }

    // A time with no offset falls back to the date (see docs/fhir-verified-sources.md).
    #[test]
    fn a_time_without_an_offset_becomes_the_date() {
        let obs = with_times(snomed("385093006", "Pneumonia"), Some(value("20140227101500")), None);

        let conditions = convert(Some("active"), vec![obs]);

        assert_eq!(conditions[0].onset_date_time.as_deref(), Some("2014-02-27"));
    }

    // ---- conditions_from_section ----

    #[test]
    fn entries_are_flattened_in_document_order_and_empty_ones_are_skipped() {
        let section = Section {
            template_ids: vec![],
            code: None,
            title: None,
            text: None,
            entries: vec![
                entry_from(act_with(Some("active"), vec![snomed("1", "First")])),
                Entry { clinical_statement: None },
                entry_from(act_with(
                    Some("active"),
                    vec![snomed("2", "Second"), snomed("3", "Third")],
                )),
            ],
        };

        let texts: Vec<_> = conditions_from_section(&section)
            .iter()
            .map(|c| c.code.as_ref().unwrap().text.clone().unwrap())
            .collect();

        assert_eq!(texts, ["First", "Second", "Third"]);
    }

    #[test]
    fn conditions_from_entry_matches_the_active_problem_fixture() {
        let section = problem_section("sample-documents/problems/activeProblem.xml").unwrap();
        let raw = std::fs::read_to_string("sample-documents/fhir/activeProblem.conditions.json").unwrap();
        let expected: serde_json::Value = serde_json::from_str(&raw).unwrap();

        let conditions = conditions_from_entry(&section.entries[0]);

        assert_eq!(serde_json::to_value(&conditions).unwrap(), expected);
    }
}
