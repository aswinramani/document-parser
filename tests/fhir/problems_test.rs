use clinical_document_parser::fhir::mapping::code_to_codeable_concept;
use clinical_document_parser::utils::common_structs::{Code, Translation};
use serde_json::{json, Value};
use std::fs;

fn code(code: Option<&str>, display: Option<&str>, system: Option<&str>) -> Code {
    Code {
        code: code.map(str::to_string),
        display_name: display.map(str::to_string),
        code_system: system.map(str::to_string),
        code_system_name: None,
        null_flavor: None,
        xsi_type: None,
        translations: vec![],
    }
}

#[test]
fn snomed_code_matches_the_active_problem_fixture() {
    let input = code(
        Some("385093006"),
        Some("Community acquired pneumonia"),
        Some("2.16.840.1.113883.6.96"),
    );

    let raw = fs::read_to_string("sample-documents/fhir/activeProblem.conditions.json").unwrap();
    let expected: Value = serde_json::from_str(&raw).unwrap();

    let concept = code_to_codeable_concept(&input).unwrap();
    assert_eq!(serde_json::to_value(&concept).unwrap(), expected[0]["code"]);
}

#[test]
fn code_without_a_system_keeps_code_and_display_but_no_system_key() {
    let input = code(Some("385093006"), Some("Community acquired pneumonia"), None);

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(
        serde_json::to_value(&concept).unwrap(),
        json!({
            "coding": [{ "code": "385093006", "display": "Community acquired pneumonia" }],
            "text": "Community acquired pneumonia"
        })
    );
}

#[test]
fn unknown_oid_falls_back_to_a_urn() {
    let input = code(Some("X1"), None, Some("1.2.3.4"));

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(concept.coding[0].system.as_deref(), Some("urn:oid:1.2.3.4"));
}

#[test]
fn null_flavor_without_text_gives_none() {
    let mut input = code(None, None, None);
    input.null_flavor = Some("UNK".to_string());

    assert_eq!(code_to_codeable_concept(&input), None);
}

#[test]
fn null_flavor_with_display_keeps_only_the_text() {
    let mut input = code(None, Some("Chest pain"), None);
    input.null_flavor = Some("OTH".to_string());

    let concept = code_to_codeable_concept(&input).unwrap();

    assert!(concept.coding.is_empty());
    assert_eq!(concept.text.as_deref(), Some("Chest pain"));
}

#[test]
fn translation_becomes_a_second_coding() {
    let mut input = code(
        Some("55607006"),
        Some("Problem"),
        Some("2.16.840.1.113883.6.96"),
    );
    input.translations.push(Translation {
        xsi_type: None,
        code: Some("75326-9".to_string()),
        display_name: Some("Problem".to_string()),
        code_system: Some("2.16.840.1.113883.6.1".to_string()),
        code_system_name: None,
        null_flavor: None,
    });

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(concept.coding.len(), 2);
    assert_eq!(concept.coding[1].system.as_deref(), Some("http://loinc.org"));
    assert_eq!(concept.coding[1].code.as_deref(), Some("75326-9"));
}

#[test]
fn empty_strings_count_as_absent() {
    let input = code(Some(""), Some(""), Some(""));

    assert_eq!(code_to_codeable_concept(&input), None);
}

fn translation(code: Option<&str>, display: Option<&str>, system: Option<&str>) -> Translation {
    Translation {
        xsi_type: None,
        code: code.map(str::to_string),
        display_name: display.map(str::to_string),
        code_system: system.map(str::to_string),
        code_system_name: None,
        null_flavor: None,
    }
}

#[test]
fn whitespace_only_values_count_as_absent() {
    let input = code(Some("  "), Some(" "), Some("2.16.840.1.113883.6.96"));

    assert_eq!(code_to_codeable_concept(&input), None);
}

#[test]
fn values_are_trimmed() {
    let input = code(Some("A01 "), Some(" Typhoid "), Some(" 2.16.840.1.113883.6.3 "));

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(
        serde_json::to_value(&concept).unwrap(),
        json!({
            "coding": [{
                "system": "http://hl7.org/fhir/sid/icd-10",
                "code": "A01",
                "display": "Typhoid"
            }],
            "text": "Typhoid"
        })
    );
}

#[test]
fn empty_system_keeps_the_code_without_a_system_key() {
    let input = code(Some("X"), None, Some(""));

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(
        serde_json::to_value(&concept).unwrap(),
        json!({ "coding": [{ "code": "X" }] })
    );
}

#[test]
fn empty_code_with_display_gives_text_only() {
    let input = code(Some(""), Some("Foo"), None);

    let concept = code_to_codeable_concept(&input).unwrap();

    assert!(concept.coding.is_empty());
    assert_eq!(concept.text.as_deref(), Some("Foo"));
}

#[test]
fn text_only_concept_has_no_coding_key() {
    let input = code(None, Some("Chest pain"), None);

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(serde_json::to_value(&concept).unwrap(), json!({ "text": "Chest pain" }));
}

#[test]
fn translation_without_a_code_is_skipped() {
    let mut input = code(Some("55607006"), None, Some("2.16.840.1.113883.6.96"));
    input.translations.push(translation(None, None, Some("2.16.840.1.113883.6.1")));

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(concept.coding.len(), 1);
}

#[test]
fn translation_without_a_system_keeps_its_code_without_a_system_key() {
    let mut input = code(Some("55607006"), None, Some("2.16.840.1.113883.6.96"));
    input.translations.push(translation(Some("L1"), None, None));

    let concept = code_to_codeable_concept(&input).unwrap();
    let json = serde_json::to_value(&concept).unwrap();

    assert_eq!(json["coding"][1], json!({ "code": "L1" }));
}

#[test]
fn text_falls_back_to_the_first_translation_display() {
    let mut input = code(Some("55607006"), None, Some("2.16.840.1.113883.6.96"));
    input.translations.push(translation(Some("A"), None, None));
    input.translations.push(translation(Some("B"), Some("Problem"), None));

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(concept.text.as_deref(), Some("Problem"));
}

#[test]
fn primary_display_wins_over_translation_display() {
    let mut input = code(Some("55607006"), Some("Primary"), Some("2.16.840.1.113883.6.96"));
    input.translations.push(translation(Some("A"), Some("Other"), None));

    let concept = code_to_codeable_concept(&input).unwrap();

    assert_eq!(concept.text.as_deref(), Some("Primary"));
}
