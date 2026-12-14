use clinical_document_parser::fhir::mapping::hl7_time_to_fhir;

// Rules and their sources: docs/fhir-verified-sources.md ("Dates").
// Verified in R4: seconds required with a time (zero-fill allowed), time zone
// required with a time, offset Z or +/-hh:mm (hours 00-13, or exactly 14:00),
// fractions allowed, seconds may be 60, 24:00 not allowed, dates must be real.
// Project choices (assumption): a time with no offset becomes the date only;
// an offset on a date-only value is dropped; missing minutes are zero-filled.

fn check(input: &str, expected: Option<&str>) {
    assert_eq!(
        hl7_time_to_fhir(input).as_deref(),
        expected,
        "input: {input:?}"
    );
}

#[test]
fn date_only_values_keep_their_precision() {
    check("2014", Some("2014"));
    check("201402", Some("2014-02"));
    check("20140227", Some("2014-02-27"));
}

#[test]
fn an_offset_on_a_date_only_value_is_dropped() {
    check("20140227-0500", Some("2014-02-27"));
    check("201402-0500", Some("2014-02"));
    check("2014-0500", Some("2014"));
}

#[test]
fn a_full_time_with_an_offset_gets_colons_and_a_colon_offset() {
    check("20140227101530-0500", Some("2014-02-27T10:15:30-05:00"));
    check("20140227101530+0530", Some("2014-02-27T10:15:30+05:30"));
}

#[test]
fn missing_minutes_and_seconds_are_zero_filled() {
    check("201402271015-0500", Some("2014-02-27T10:15:00-05:00"));
    check("2014022710-0500", Some("2014-02-27T10:00:00-05:00"));
}

#[test]
fn fractional_seconds_are_kept_as_written() {
    check("20140227101530.250+0100", Some("2014-02-27T10:15:30.250+01:00"));
    check("20140227101530.5-0500", Some("2014-02-27T10:15:30.5-05:00"));
}

#[test]
fn offset_forms() {
    check("20140227101530Z", Some("2014-02-27T10:15:30Z"));
    check("20140227101530+0000", Some("2014-02-27T10:15:30+00:00"));
    check("20140227101530-05", Some("2014-02-27T10:15:30-05:00"));
    check("20140227101530+1400", Some("2014-02-27T10:15:30+14:00"));
    check("20140227101530-1400", Some("2014-02-27T10:15:30-14:00"));
}

#[test]
fn a_time_without_an_offset_falls_back_to_the_date() {
    check("20140227101530", Some("2014-02-27"));
    check("20140227101530.250", Some("2014-02-27"));
    check("201402271015", Some("2014-02-27"));
    check("2014022710", Some("2014-02-27"));
}

#[test]
fn leap_seconds_are_allowed() {
    check("20161231235960+0000", Some("2016-12-31T23:59:60+00:00"));
}

#[test]
fn days_must_exist_in_the_month() {
    check("20140230", None);
    check("20140431", None);
    check("20140100", None);
    check("20141301", None);
    check("20140001", None);
}

#[test]
fn leap_years_follow_the_gregorian_rule() {
    check("20240229", Some("2024-02-29"));
    check("20000229", Some("2000-02-29"));
    check("20230229", None);
    check("19000229", None);
}

#[test]
fn hours_minutes_and_seconds_must_be_in_range() {
    check("20140227240000-0500", None);
    check("20140227106000-0500", None);
    check("20140227101561-0500", None);
    check("20140227250000-0500", None);
}

#[test]
fn offsets_must_be_in_range() {
    check("20140227101530-9900", None);
    check("20140227101530+1401", None);
    check("20140227101530+0560", None);
    check("20140227-9900", None);
}

#[test]
fn malformed_input_returns_none() {
    check("", None);
    check("abc", None);
    check("20140", None);
    check("2014-02", None);
    check("2014022710153", None);
    check("20140227101530-", None);
    check("20140227101530-05000", None);
    check("20140227101530.-0500", None);
    check("201402271015.5-0500", None);
    check("-0500", None);
}
