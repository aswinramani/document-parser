# FHIR verified sources

A log of what has been checked against a named source for the C-CDA to FHIR R4 conversion. It exists so a check is not repeated from scratch, and so source comments in `src/fhir/` can point to a row here.

## Rules for this file

- **FHIR R4 only** (see `AGENTS.md`). R5 is listed only where it differs and matters for a later move; it is never a reason to change R4 output.
- A row says **verified** only if a primary source was fetched. The `fhir-mapping-verifier` agent is read-only: it proposes rows, the owner (or an agent the owner asks) adds them.
- Primary sources: the HL7 FHIR R4 pages, the C-CDA on FHIR guide, or the code system's owner.
- Verdicts: **verified**, **wrong**, **unverifiable** (no primary source found or the page was truncated), **assumption** (a project choice, not a spec rule).
- Never put a mapping into code from a row that is not **verified**. Leave the pair out.
- Keep entries short. Add the date checked. When a row is rechecked, change the date, do not add a duplicate.
- Pages were read through a fetch tool that summarises and truncates, so quotes come from its output, not raw HTML. Recheck against the live page before relying on exact wording.

## Code systems: OID to URI

Code: `oid_to_uri` in `src/fhir/mapping.rs`.

| OID | URI | Verdict | Source | Checked |
|---|---|---|---|---|
| 2.16.840.1.113883.6.96 | `http://snomed.info/sct` | verified | https://hl7.org/fhir/R4/terminologies-systems.html | 2026-12-13 |
| 2.16.840.1.113883.6.1 | `http://loinc.org` | verified | https://hl7.org/fhir/R4/terminologies-systems.html | 2026-12-13 |
| 2.16.840.1.113883.6.3 | `http://hl7.org/fhir/sid/icd-10` | verified | https://hl7.org/fhir/R4/icd.html | 2026-12-13 |
| 2.16.840.1.113883.6.90 | `http://hl7.org/fhir/sid/icd-10-cm` | verified | https://hl7.org/fhir/R4/icd.html | 2026-12-13 |
| 1.2.276.0.76.5.554 | `http://fhir.de/CodeSystem/bfarm/icd-10-gm` | **wrong** | https://gemspec.gematik.de/ig/fhir/terminology/1.0.7/NamingSystem-ICD10GM.html | 2026-12-13 |
| any other OID | `urn:oid:<oid>` | assumption | none: this is our own fallback, not a spec rule | n/a |

Notes:

- **ICD-10-GM:** the gematik NamingSystem lists OID `1.2.276.0.76.5.548` and URI `http://fhir.de/CodeSystem/dimdi/icd-10-gm`. No source found assigns `.554` to anything, and no fetched page supports the `bfarm` URI. A search result mentioned a `bfarm` URI with `.548` on a KBV page; it was not fetched, so it is not verified. Until fixed, either correct the OID to `.548` with the `dimdi` URI, or remove the line and let the fallback apply.
- The ICD-10 and ICD-10-CM rows come from the ICD page, because `terminologies-systems` only points to it.

## Condition clinical status

Code: `clinical_status_from_act_status` in `src/fhir/mapping.rs`. System: `http://terminology.hl7.org/CodeSystem/condition-clinical` (verified at https://hl7.org/fhir/R4/codesystem-condition-clinical.html, 2026-12-13).

Source for the map: https://hl7.org/fhir/us/ccda/ConceptMap-CF-ConditionClinicalStatus.json (C-CDA on FHIR IG v2.0.0), checked 2026-12-13.

| Concern Act `statusCode` | `clinicalStatus` | Verdict |
|---|---|---|
| active | active | verified |
| completed | inactive | verified (relationship "wider") |
| aborted | inactive | verified (relationship "wider") |
| suspended | inactive | verified (relationship "wider") |
| any other (for example `new`, `nullified`) | none | unverifiable: the ConceptMap has exactly four rows; returning `None` is a project choice |

Rules from https://hl7.org/fhir/us/ccda/en/CF-problems.html (2026-12-13):

- The Concern Act `statusCode` is **only a fallback**. The guide says it is to be used only if the Problem Status observation (code `33999-4`) is missing.
- If the Problem Observation has `effectiveTime/high` (or `high/@nullFlavor=UNK`), the `clinicalStatus` must be `inactive`, `remission` or `resolved`. The current function takes only a status string and cannot enforce this.
- The Problem Observation `value` is the diagnosis (`Condition.code`); it does not drive `clinicalStatus`.
- **Not yet verified:** the Problem Status observation map (ConceptMap CF-ProblemStatus). A search result listed six SNOMED pairs (55561003 active, 73425007 inactive, 413322009 resolved, 277022003 remission, 263855007 relapse, 246455001 recurrence). That was snippet text only. **Do not put these in code until the ConceptMap itself is fetched.**

**Project decisions (owner, 2026-12-15), built on the rules above:**

- A concern act can hold several problems. Every `SUBJ` entry relationship of the act that holds an observation gives one Condition, in document order; nested relationships inside an observation (age at onset, problem status) are not problems.
- `onsetDateTime` comes from the observation's `effectiveTime/low`, and `abatementDateTime` from its `effectiveTime/high`. The act's own `effectiveTime` is when the concern was authored and is not used.
- If the observation has an end (`high` with a value, or `high` with `nullFlavor="UNK"`), `clinicalStatus` becomes `inactive` whatever the act says, because R4 con-4 forbids an active Condition with an abatement and the C-CDA on FHIR guide lets the observation win. `inactive` is chosen because `resolved` and `remission` need the Problem Status observation, which is not mapped yet. Any other `high` null flavor (such as `NA`) and a bare `<high/>` do not end the problem.
- A Condition is emitted when the observation gives a code, an onset or an abatement. A text-only code is kept (valid R4). The act status alone does not make a Condition.

## Dates

Code: `hl7_time_to_fhir` in `src/fhir/mapping.rs`. Source: https://hl7.org/fhir/R4/datatypes.html#dateTime (2026-12-13).

| Rule | Verdict |
|---|---|
| Formats `YYYY`, `YYYY-MM`, `YYYY-MM-DD`, `YYYY-MM-DDThh:mm:ss+zz:zz` | verified |
| If hours and minutes are given, a time zone SHALL be populated | verified |
| 4, 6 and 8 digit HL7 values map to the three date forms | verified |
| Values with a time (12 or 14+ digits) return `None` | unverifiable as intended behaviour: conformant but loses data |

Rechecked 2026-12-15 against https://hl7.org/fhir/R4/datatypes.html ("Datatypes - FHIR v4.0.1"). The fetch tool truncated the page at about 40,000 of 390,000 characters, but the primitive types table was in the part read. Quotes are the tool's output.

| Rule for `dateTime` | Source wording | Verdict |
|---|---|---|
| Seconds are required when a time is present; zero-filled is allowed | "Seconds must be provided due to schema type constraints but may be zero-filled" | verified |
| A time zone is required when a time is present | "If hours and minutes are specified, a time zone SHALL be populated." | verified |
| Offset is `Z` or `+hh:mm` / `-hh:mm`, hours 00 to 13 with any minutes 00 to 59, or exactly 14:00 | regex fragment `(Z\|(\+\|-)((0[0-9]\|1[0-3]):[0-5][0-9]\|14:00))`; `+00:00` is allowed by the regex, the prose does not mention it | verified (regex) |
| Fractional seconds: a dot and one or more digits, no maximum | regex fragment `(\.[0-9]+)` | verified (regex) |
| Seconds may be 60 (leap second) | "Leap second are allowed in the datetime, instant and time types." | verified |
| The time `24:00` is not allowed | "The time "24:00" is not allowed." | verified |
| Dates must be real dates | "Dates SHALL be valid dates." The regexes are "informative, not normative" and "may allow a broader set of values than are actually valid (e.g. leap years)", so our own calendar check is needed | verified |
| A `date` carries no time zone | for the `date` type: "There SHALL be no time zone". For `dateTime` the regex allows a zone only after a time | verified for `date`; for `dateTime` inferred from the regex |

**Not found in any HL7 page read (2026-12-15):**

- Any rule for converting a CDA `TS` to a FHIR `dateTime`. The R4 mappings page only lists `dateTime` against RIM `TS` (https://hl7.org/fhir/R4/datatypes-mappings.html). The C-CDA on FHIR build page was an empty placeholder, and `https://hl7.org/fhir/R4/cda.html` returned 404.
- What C-CDA requires about a time zone offset on a `TS`.
- What a converter should do with a `TS` that has a time but no offset, or an offset but only date precision.

**Therefore these are project choices (assumption), not spec rules:**

- A `TS` with a time but no offset becomes the date only. The spec forbids a time without a zone, and nothing found says which zone to assume, so we do not invent one.
- A `TS` with an offset but only date precision becomes the date, and the offset is dropped.
- A `TS` with hours only, or hours and minutes, is zero-filled to `hh:mm:ss`. The spec explicitly allows zero-filled seconds; minutes are not mentioned, so zero-filling them is our choice.

Known gaps in the current code (from the check, not yet fixed):

- A value with a time zone offset, such as `20200101120000-0500`, returns `None` because of the all-digits check.
- There is no month or day range check: `20201399` passes.

## Coding and CodeableConcept

Source: https://hl7.org/fhir/R4/datatypes.html (checked 2026-12-13).

| Item | R4 | R5 | Verdict |
|---|---|---|---|
| `Coding.system` | 0..1 (uri) | 0..1 | verified |
| `Coding.code` | 0..1 (code) | 0..1 | verified for R4; R5 invariant detail unverifiable |
| Invariant tying `code` to `system` | none listed | unverifiable | verified for R4 |

Spec text on a code without a system (R4, quoted from the fetch tool's output):

- "In some cases, the `system` might not be known - only the code is known."
- "No useful processing of the code may be performed unless the system can be safely inferred by the context."
- "This practice should be avoided where possible."

**Project decision (owner, 2026-12-13):** when a coded value has a `code` but no `codeSystem`, still emit the `Coding` with `code` and `display`, and leave `system` out. This is valid in R4 and R5 because `Coding.system` is 0..1. Never derive or assume a system from the code, from its shape, or from `codeSystemName`: the spec says no useful processing is possible unless the system can be safely inferred by context, and codes from different systems can clash. Keep `display_name` as `CodeableConcept.text`, or the first translation display if the primary has none. Trim every value and treat a blank one as absent (owner decision, 2026-12-13; the spec wording on whitespace has not been fetched). A coded value with no `code` (for example a null flavor) produces no `Coding`; if there are also no codings and no text, produce nothing. A test must assert that the serialised `Coding` has no `system` key.

## JSON serialisation rules

Source: https://hl7.org/fhir/R4/json.html (checked 2026-12-13).

| Rule | R4 | Verdict |
|---|---|---|
| `null` | never allowed, except in repeating primitive arrays to align `id` and `extension` arrays | verified |
| Empty string | "String property values can never be empty." | verified |
| Empty array | "JSON objects and arrays are never empty"; omit a property if it is empty | verified |
| Empty object | "Objects are never empty." | verified |

Consequences for the Rust types: every `Option` field needs `skip_serializing_if = "Option::is_none"`, every `Vec` needs `skip_serializing_if = "Vec::is_empty"`, and a `CodeableConcept` with no codings and no text must not be emitted. R5 repeats the null, string and object rules; its empty-array wording was not read.

## Condition resource

Sources: https://hl7.org/fhir/R4/condition.html and https://hl7.org/fhir/R5/condition.html (checked 2026-12-13).

| Item | R4 | R5 |
|---|---|---|
| `subject` | 1..1, Reference(Patient or Group). **Not yet in our `Condition` type.** | 1..1 |
| `clinicalStatus` | 0..1, required binding to condition-clinical | 1..1 (R5 raised the minimum), `unknown` added |
| `code` | 0..1, example binding | 0..1, example binding |
| `onset[x]` | 0..1, one of dateTime, Age, Period, Range, string | same |

R4 invariants (verified): con-1 stage needs summary or assessment; con-2 evidence needs code or details; con-3 `clinicalStatus` SHALL be present if `verificationStatus` is not entered-in-error and category is problem-list-item (guideline); con-4 if abated, `clinicalStatus` must be inactive, resolved or remission; con-5 `clinicalStatus` SHALL NOT be present if `verificationStatus` is entered-in-error.

R5 numbering differs (con-2 and con-3 mean different things). Do not carry R4 invariant numbers over to R5. R5 con-4 and con-5 were not found in the part of the page read: unverifiable.

The example resource with a coding that has no system was checked against all of the above and is structurally valid in R4 and R5. A validator will probably still warn; a profile such as US Core would reject it.

## Open items

1. Fix or remove the ICD-10-GM line in `oid_to_uri`.
2. Add source comments to `clinical_status_from_act_status` and `hl7_time_to_fhir`, pointing to the rows above.
3. Fetch the CF-ProblemStatus ConceptMap before adding Problem Status observation mappings.
4. Add `subject` to the `Condition` type (required in R4).
5. Rewrite `hl7_time_to_fhir` for times, offsets and a calendar check (owner decided on 2026-12-15 to handle all forms; the policy choices are listed under Dates).
6. Find a primary source for the C-CDA time zone requirement (C-CDA R2.1 or CDA R2 specification). Until then the no-offset fallback stays an assumption.
