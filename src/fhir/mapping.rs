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

// HL7 TS (YYYY[MM[DD[HH[MM[SS[.S+]]]]]][+/-ZZ[zz] | Z]) -> FHIR R4 dateTime.
// Rules and sources: docs/fhir-verified-sources.md ("Dates").
// Verified in R4: seconds and a time zone are required once a time is present
// (zero-filled seconds are allowed); the offset is Z or +/-hh:mm up to 14:00;
// seconds may be 60; 24:00 is not allowed; dates must be real dates.
// Our own choices (assumption, not spec rules):
// - a time with no offset becomes the date only, because no zone may be invented;
// - an offset on a date-only value is validated, then dropped;
// - missing minutes and seconds are zero-filled.
// Returns None for anything malformed or out of range.
pub fn hl7_time_to_fhir(value: &str) -> Option<String> {
    // Split off the offset first: it starts at the first 'Z', '+' or '-'.
    // `find` returns the byte index of an ASCII char, so slicing there is safe.
    let (rest, offset) = match value.find(['Z', '+', '-']) {
        Some(i) => (&value[..i], Some(&value[i..])),
        None => (value, None),
    };
    let (digits, fraction) = match rest.split_once('.') {
        Some((digits, fraction)) => (digits, Some(fraction)),
        None => (rest, None),
    };

    // All-ASCII-digit input makes the byte-index slicing below safe.
    if !all_digits(digits) || !matches!(digits.len(), 4 | 6 | 8 | 10 | 12 | 14) {
        return None;
    }
    // A fraction belongs to the seconds, so it needs the full 14 digits.
    if let Some(fraction) = fraction
        && (digits.len() != 14 || !all_digits(fraction))
    {
        return None;
    }
    // A short offset (-05) is only accepted next to a time. Without this,
    // the ISO-style text "2014-02" would parse as year 2014, offset -02.
    let offset = match offset {
        Some(offset) => Some(parse_offset(offset, digits.len() >= 10)?),
        None => None,
    };

    let year: u32 = digits[0..4].parse().ok()?;
    if year == 0 {
        return None; // FHIR years start at 0001
    }
    let mut date = digits[0..4].to_string();
    if digits.len() >= 6 {
        let month: u32 = digits[4..6].parse().ok()?;
        if !(1..=12).contains(&month) {
            return None;
        }
        date.push('-');
        date.push_str(&digits[4..6]);
        if digits.len() >= 8 {
            let day: u32 = digits[6..8].parse().ok()?;
            if day < 1 || day > days_in_month(year, month) {
                return None;
            }
            date.push('-');
            date.push_str(&digits[6..8]);
        }
    }
    if digits.len() <= 8 {
        return Some(date);
    }

    // Validate the time even when it will be dropped, so bad input is never
    // accepted just because it has no offset.
    let hour: u32 = digits[8..10].parse().ok()?;
    let minute: u32 = if digits.len() >= 12 { digits[10..12].parse().ok()? } else { 0 };
    let second: u32 = if digits.len() == 14 { digits[12..14].parse().ok()? } else { 0 };
    if hour > 23 || minute > 59 || second > 60 {
        return None;
    }

    let Some(offset) = offset else {
        return Some(date);
    };
    let fraction = fraction.map(|f| format!(".{f}")).unwrap_or_default();
    Some(format!("{date}T{hour:02}:{minute:02}:{second:02}{fraction}{offset}"))
}

fn all_digits(text: &str) -> bool {
    !text.is_empty() && text.bytes().all(|b| b.is_ascii_digit())
}

fn is_leap_year(year: u32) -> bool {
    (year.is_multiple_of(4) && !year.is_multiple_of(100)) || year.is_multiple_of(400)
}

fn days_in_month(year: u32, month: u32) -> u32 {
    match month {
        2 if is_leap_year(year) => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        _ => 31,
    }
}

// "Z", "+hhmm", "-hhmm", and (if allowed) "+hh" / "-hh" -> "Z" or "+hh:mm".
// FHIR allows hours 00-13 with minutes 00-59, or exactly 14:00.
fn parse_offset(offset: &str, allow_hours_only: bool) -> Option<String> {
    if offset == "Z" {
        return Some("Z".to_string());
    }
    let sign = offset.chars().next()?;
    if sign != '+' && sign != '-' {
        return None;
    }
    let digits = &offset[1..];
    if !all_digits(digits) {
        return None;
    }
    let (hours, minutes) = match digits.len() {
        2 if allow_hours_only => (digits, "00"),
        4 => (&digits[..2], &digits[2..]),
        _ => return None,
    };
    let (h, m): (u32, u32) = (hours.parse().ok()?, minutes.parse().ok()?);
    if m > 59 || h > 14 || (h == 14 && m != 0) {
        return None;
    }
    Some(format!("{sign}{hours}:{minutes}"))
}

pub fn clinical_status_from_act_status(status_code: &str) -> Option<CodeableConcept> {
    let code = match status_code {
        "active" => "active",
        "completed" | "aborted" | "suspended" => "inactive",
        _ => return None,
    };
    Some(clinical_status(code))
}

// Used when the problem observation has an end date. FHIR R4 invariant con-4
// requires inactive, resolved or remission then, and the C-CDA on FHIR guide
// makes the observation win over the act status (docs/fhir-verified-sources.md,
// "Condition clinical status"). `inactive` is the generic choice: resolved and
// remission need the Problem Status observation, which is not mapped yet.
pub fn inactive_clinical_status() -> CodeableConcept {
    clinical_status("inactive")
}

fn clinical_status(code: &str) -> CodeableConcept {
    CodeableConcept {
        coding: vec![Coding {
            system: Some("http://terminology.hl7.org/CodeSystem/condition-clinical".to_string()),
            code: Some(code.to_string()),
            display: None,
        }],
        text: None,
    }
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
