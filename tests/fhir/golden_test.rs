use clinical_document_parser::fhir::problems::conditions_from_section;
use clinical_document_parser::parser::problem_section;
use serde_json::Value;
use std::fs;

// Expected JSON was written by hand from the XML, not generated from our output.
fn assert_matches_golden(name: &str) {
    let section = problem_section(&format!("sample-documents/problems/{name}.xml")).unwrap();
    let raw = fs::read_to_string(format!("sample-documents/fhir/{name}.conditions.json")).unwrap();
    let expected: Value = serde_json::from_str(&raw).unwrap();

    let actual = serde_json::to_value(conditions_from_section(&section)).unwrap();

    assert_eq!(actual, expected);
}

#[test]
fn active_problem_matches_golden() {
    assert_matches_golden("activeProblem");
}

// Act status completed becomes inactive; the two translations become extra
// codings. ICD-9 (6.103) has no verified URI, so it keeps the urn:oid fallback.
#[test]
fn resolved_problem_matches_golden() {
    assert_matches_golden("resolvedProblem");
}

// The nested date-of-diagnosis act is ignored: onset is the observation's low.
#[test]
fn date_of_diagnosis_matches_golden() {
    assert_matches_golden("dateOfDiagnosis");
}

// Only the act's own SUBJ relationships are problems. The age-at-onset (PQ) and
// problem-status (REFR) observations nested inside the problem are not.
#[test]
fn nested_relationships_match_golden() {
    assert_matches_golden("nestedRelationships");
}

// Entry order in the XML: 3 = resolved, end date unknown (UNK) -> inactive, no
// abatement; 5 = bare <high/> -> onset only; 6 = high with a value -> inactive
// plus abatement. Entries 0, 1, 2, 4 and 7 have no coded value and no usable
// onset or end, so nothing converts. Entry 1 has a single effectiveTime value,
// which is not mapped to onset (it is the time of the observation).
#[test]
fn effective_time_forms_match_golden() {
    assert_matches_golden("effectiveTimeForms");
}

// No value and no times anywhere, so nothing converts.
#[test]
fn act_with_children_gives_no_conditions() {
    let section = problem_section("sample-documents/problems/actWithChildren.xml").unwrap();

    assert!(conditions_from_section(&section).is_empty());
}
