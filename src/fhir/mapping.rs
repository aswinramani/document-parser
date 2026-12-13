use super::datatypes::{CodeableConcept, Coding};
use crate::utils::common_structs::Code;

// OID -> FHIR system URI pairs, each checked against an official source:
// hl7.org/fhir/R4/terminologies-systems.html, hl7.org/fhir/R4/icd.html,
// and the BfArM terminology server (ICD-10-GM).
pub fn oid_to_uri(oid: &str) -> String {
    match oid {
        "2.16.840.1.113883.6.96" => "http://snomed.info/sct".to_string(),
        "2.16.840.1.113883.6.1" => "http://loinc.org".to_string(),
        "2.16.840.1.113883.6.3" => "http://hl7.org/fhir/sid/icd-10".to_string(),
        "2.16.840.1.113883.6.90" => "http://hl7.org/fhir/sid/icd-10-cm".to_string(),
        "1.2.276.0.76.5.554" => "http://fhir.de/CodeSystem/bfarm/icd-10-gm".to_string(),
        other => format!("urn:oid:{other}"),
    }
}

pub fn hl7_time_to_fhir(value: &str) -> Option<String> {
    if !value.chars().all(|c| c.is_ascii_digit()) {
        return None;
    }
    match value.len() {
        4 => Some(value.to_string()),
        6 => Some(format!("{}-{}", &value[0..4], &value[4..6])),
        8 => Some(format!("{}-{}-{}", &value[0..4], &value[4..6], &value[6..8])),
        _ => None,
    }
}

pub fn clinical_status_from_act_status(status_code: &str) -> Option<CodeableConcept> {
    let code = match status_code {
        "active" => "active",
        "completed" | "aborted" | "suspended" => "inactive",
        _ => return None,
    };
    Some(CodeableConcept {
        coding: vec![Coding {
            system: Some("http://terminology.hl7.org/CodeSystem/condition-clinical".to_string()),
            code: Some(code.to_string()),
            display: None,
        }],
        text: None,
    })
}

// Decision in docs/fhir-verified-sources.md ("Coding and CodeableConcept"):
// Coding.system is 0..1 in FHIR R4, so a code without a codeSystem keeps its
// code and display and simply has no system. The system is never guessed.
pub fn code_to_codeable_concept(code: &Code) -> Option<CodeableConcept> {
    let mut coding = Vec::new();
    coding.extend(build_coding(
        code.code.as_deref(),
        code.display_name.as_deref(),
        code.code_system.as_deref(),
    ));
    for translation in &code.translations {
        coding.extend(build_coding(
            translation.code.as_deref(),
            translation.display_name.as_deref(),
            translation.code_system.as_deref(),
        ));
    }

    // text: the primary display, or else the first translation display.
    let text = non_empty(code.display_name.as_deref())
        .or_else(|| {
            code.translations
                .iter()
                .find_map(|t| non_empty(t.display_name.as_deref()))
        })
        .map(str::to_string);
    if coding.is_empty() && text.is_none() {
        return None;
    }
    Some(CodeableConcept { coding, text })
}

// A Coding needs a code; without one (for example a nullFlavor) there is nothing to emit.
fn build_coding(code: Option<&str>, display: Option<&str>, system: Option<&str>) -> Option<Coding> {
    let code = non_empty(code)?;
    Some(Coding {
        system: non_empty(system).map(oid_to_uri),
        code: Some(code.to_string()),
        display: non_empty(display).map(str::to_string),
    })
}

// FHIR JSON never allows empty strings, and pretty-printed XML can leave stray
// whitespace around values, so trim and treat a blank attribute as absent.
fn non_empty(value: Option<&str>) -> Option<&str> {
    value.map(str::trim).filter(|v| !v.is_empty())
}
