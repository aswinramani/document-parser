"""Build admissions.csv: one row per index admission with a 30-day readmission label.

Reads Synthea CSV tables (encounters, patients, conditions) with Polars.
Every feature uses only information dated on or before the index discharge.
"""

import re

import polars as pl

import config

WINDOW = config.READMISSION_WINDOW_DAYS


def read_tables(name: str, columns: list, id_columns: list) -> pl.DataFrame:
    """Read one Synthea CSV table from every batch and stack them.

    Patient IDs are prefixed with the batch name so IDs from different batches
    can never collide, and a `state` column records where each row came from.
    """
    frames = []
    for batch in config.BATCHES:
        frame = pl.read_csv(config.csv_dir(batch) / f"{name}.csv", columns=columns).with_columns(
            *[(pl.lit(f"{batch}:") + pl.col(c)).alias(c) for c in id_columns],
            pl.lit(config.STATE_OF_BATCH[batch]).alias("state"),
        )
        frames.append(frame)
    return pl.concat(frames)


def load_inpatient_stays() -> pl.DataFrame:
    """Inpatient encounters with parsed dates (Synthea times are UTC)."""
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    return (
        read_tables(
            "encounters",
            ["PATIENT", "START", "STOP", "ENCOUNTERCLASS", "REASONDESCRIPTION"],
            ["PATIENT"],
        )
        .filter(pl.col("ENCOUNTERCLASS") == "inpatient")
        .with_columns(
            pl.col("START").str.strptime(pl.Datetime, fmt).dt.date().alias("start_date"),
            pl.col("STOP").str.strptime(pl.Datetime, fmt).dt.date().alias("stop_date"),
            pl.col("REASONDESCRIPTION").alias("reason"),
        )
        .select("PATIENT", "start_date", "stop_date", "reason")
    )


def merge_contiguous_stays(stays: pl.DataFrame) -> pl.DataFrame:
    """Merge back-to-back inpatient encounters into one admission.

    Synthea can split one hospital stay into several encounters. A stay that
    starts on or before the previous stay's last day is a continuation, not a
    readmission.
    """
    ordered = stays.sort("PATIENT", "start_date", "stop_date")
    with_group = ordered.with_columns(
        prev_stop_max=pl.col("stop_date").cum_max().shift(1).over("PATIENT"),
    ).with_columns(
        new_admission=(
            pl.col("prev_stop_max").is_null() | (pl.col("start_date") > pl.col("prev_stop_max"))
        ).cast(pl.Int32),
    ).with_columns(
        admission_no=pl.col("new_admission").cum_sum().over("PATIENT"),
    )
    return (
        with_group.group_by("PATIENT", "admission_no")
        .agg(
            pl.col("start_date").min().alias("admit_date"),
            pl.col("stop_date").max().alias("discharge_date"),
            pl.col("reason").drop_nulls().first().alias("reason"),
        )
        .sort("PATIENT", "admit_date")
        .with_columns(
            admission_id=pl.format("{}-{}", pl.col("PATIENT"), pl.col("admission_no")),
            is_planned=pl.col("reason").str.contains(config.PLANNED_REASON_PATTERN).fill_null(False),
        )
    )


def add_label_and_history(adm: pl.DataFrame, encounters_all: pl.DataFrame) -> pl.DataFrame:
    """Label (next UNPLANNED admission 1..30 days after discharge) and history features."""
    adm = adm.with_columns(
        unplanned_admit=pl.when(~pl.col("is_planned")).then(pl.col("admit_date")),
    ).with_columns(
        # Date of the next unplanned admission after this one (planned stays are skipped).
        next_admit=pl.col("unplanned_admit").shift(-1).backward_fill().over("PATIENT"),
        prior_admissions=pl.col("admit_date").cum_count().over("PATIENT") - 1,
        prev_discharge=pl.col("discharge_date").shift(1).over("PATIENT"),
    ).with_columns(
        gap_days=(pl.col("next_admit") - pl.col("discharge_date")).dt.total_days(),
        readmitted_30d=(
            (pl.col("next_admit") - pl.col("discharge_date")).dt.total_days() <= WINDOW
        ).fill_null(False).cast(pl.Int8),
        length_of_stay_days=(pl.col("discharge_date") - pl.col("admit_date")).dt.total_days() + 1,
        days_since_last_discharge=(pl.col("admit_date") - pl.col("prev_discharge")).dt.total_days(),
    )

    # Emergency visits in the lookback window before admission (known before discharge).
    lookback = config.EMERGENCY_LOOKBACK_DAYS
    emergency = encounters_all.filter(pl.col("ENCOUNTERCLASS") == "emergency").select(
        "PATIENT", "ed_date"
    )
    ed_counts = (
        adm.select("admission_id", "PATIENT", "admit_date")
        .join(emergency, on="PATIENT", how="left")
        .filter(
            (pl.col("ed_date") < pl.col("admit_date"))
            & (pl.col("ed_date") >= pl.col("admit_date") - pl.duration(days=lookback))
        )
        .group_by("admission_id")
        .agg(pl.len().alias("ed_visits_prior_180d"))
    )
    return adm.join(ed_counts, on="admission_id", how="left").with_columns(
        pl.col("ed_visits_prior_180d").fill_null(0)
    )


def add_patient_features(adm: pl.DataFrame, patients: pl.DataFrame) -> pl.DataFrame:
    """Join demographics; age at admission."""
    return adm.join(patients, left_on="PATIENT", right_on="Id", how="left").with_columns(
        age_at_admission=((pl.col("admit_date") - pl.col("BIRTHDATE")).dt.total_days() / 365.25)
        .floor()
        .cast(pl.Int32),
    )


def slug(description: str) -> str:
    """Column-safe name for a condition, for example cond_hypertension."""
    text = re.sub(r"\s*\(disorder\)\s*$", "", description).lower()
    return "cond_" + re.sub(r"[^a-z0-9]+", "_", text).strip("_")


def add_condition_features(adm: pl.DataFrame) -> pl.DataFrame:
    """Count and flags for diseases active on the discharge date.

    Only conditions tagged (disorder) are used; findings and situations
    (employment, education, stress, medication review due) are left out.
    """
    conditions = (
        read_tables("conditions", ["START", "STOP", "PATIENT", "DESCRIPTION"], ["PATIENT"])
        .filter(pl.col("DESCRIPTION").str.ends_with("(disorder)"))
        .with_columns(
            pl.col("START").str.to_date("%Y-%m-%d"),
            pl.col("STOP").str.to_date("%Y-%m-%d", strict=False),
        )
    )
    active = (
        adm.select("admission_id", "PATIENT", "discharge_date")
        .join(conditions, on="PATIENT", how="inner")
        .filter(
            (pl.col("START") <= pl.col("discharge_date"))
            & (pl.col("STOP").is_null() | (pl.col("STOP") > pl.col("discharge_date")))
        )
    )
    # Leakage guard: no condition used here starts after the discharge date.
    assert active.filter(pl.col("START") > pl.col("discharge_date")).is_empty()

    top = (
        active.group_by("DESCRIPTION")
        .agg(pl.col("admission_id").n_unique().alias("n"))
        .sort("n", descending=True)
        .head(config.TOP_N_CONDITIONS)["DESCRIPTION"]
        .to_list()
    )
    per_admission = active.group_by("admission_id").agg(
        pl.col("DESCRIPTION").unique().alias("conds"),
        pl.col("DESCRIPTION").n_unique().alias("active_condition_count"),
    )
    flags = [pl.col("conds").list.contains(name).cast(pl.Int8).alias(slug(name)) for name in top]
    per_admission = per_admission.with_columns(flags).drop("conds")
    out = adm.join(per_admission, on="admission_id", how="left")
    fill_cols = ["active_condition_count"] + [slug(name) for name in top]
    return out.with_columns(pl.col(c).fill_null(0) for c in fill_cols)


def main() -> None:
    config.ensure_dirs()
    print(f"Batches: {', '.join(config.BATCHES)}")

    encounters_all = read_tables(
        "encounters", ["PATIENT", "START", "ENCOUNTERCLASS"], ["PATIENT"]
    ).with_columns(
        pl.col("START").str.strptime(pl.Datetime, "%Y-%m-%dT%H:%M:%SZ").dt.date().alias("ed_date")
    )
    patients = read_tables(
        "patients",
        ["Id", "BIRTHDATE", "DEATHDATE", "GENDER", "RACE", "ETHNICITY"],
        ["Id"],
    ).with_columns(
        pl.col("BIRTHDATE").str.to_date("%Y-%m-%d"),
        pl.col("DEATHDATE").str.to_date("%Y-%m-%d", strict=False),
    )

    stays = load_inpatient_stays()
    admissions = merge_contiguous_stays(stays)
    admissions = add_label_and_history(admissions, encounters_all)
    admissions = add_patient_features(admissions, patients)

    # Exclusions (report section 3.4).
    total = admissions.height
    died_in_stay = (
        pl.col("DEATHDATE").is_not_null()
        & (pl.col("DEATHDATE") >= pl.col("admit_date"))
        & (pl.col("DEATHDATE") <= pl.col("discharge_date"))
    )
    n_died = admissions.filter(died_in_stay).height
    censor_cutoff = config.DATA_END_DATE - pl.duration(days=WINDOW)
    n_censored = admissions.filter(~died_in_stay & (pl.col("discharge_date") > censor_cutoff)).height
    n_planned = admissions.filter(
        ~died_in_stay & (pl.col("discharge_date") <= censor_cutoff) & pl.col("is_planned")
    ).height
    index = admissions.filter(
        ~died_in_stay & (pl.col("discharge_date") <= censor_cutoff) & ~pl.col("is_planned")
    )

    index = add_condition_features(index)

    feature_cols = [
        "admission_id",
        "PATIENT",
        "admit_date",
        "discharge_date",
        "age_at_admission",
        "GENDER",
        "RACE",
        "ETHNICITY",
        "state",
        "length_of_stay_days",
        "prior_admissions",
        "days_since_last_discharge",
        "ed_visits_prior_180d",
        "active_condition_count",
        *[c for c in index.columns if c.startswith("cond_")],
        "readmitted_30d",
    ]
    result = index.select(feature_cols).sort("PATIENT", "admit_date")
    result.write_csv(config.ADMISSIONS_PATH)

    positives = int(result["readmitted_30d"].sum())
    print(f"Inpatient stays merged into admissions: {total}")
    print(f"  excluded, patient died during the stay: {n_died}")
    print(f"  excluded, discharge within {WINDOW} days of data end: {n_censored}")
    print(f"  excluded, planned stay (reason matches '{config.PLANNED_REASON_PATTERN}'): {n_planned}")
    print(f"Index admissions: {result.height} (patients: {result['PATIENT'].n_unique()})")
    print(f"Readmissions within {WINDOW} days: {positives} ({positives / result.height:.1%})")
    print(f"Columns: {len(result.columns)}")
    print(f"Written: {config.ADMISSIONS_PATH}")


if __name__ == "__main__":
    main()
