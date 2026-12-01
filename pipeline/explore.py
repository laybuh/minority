import glob
import json
from pathlib import Path

import pandas as pd

YEARS = list(range(2015, 2026))

GROUPS = {
    "race": [
        "Anti-Black or African American",
        "Anti-Hispanic or Latino",
        "Anti-Asian",
        "Anti-Arab",
        "Anti-American Indian or Alaska Native",
        "Anti-Native Hawaiian or Other Pacific Islander",
        "Anti-Multiple Races, Group",
        "Anti-Other Race/Ethnicity/Ancestry",
    ],
    "religion": [
        "Anti-Jewish",
        "Anti-Islamic (Muslim)",
        "Anti-Sikh",
        "Anti-Hindu",
        "Anti-Buddhist",
        "Anti-Other Religion",
        "Anti-Multiple Religions, Group",
        "Anti-Atheism/Agnosticism",
    ],
    "lgbtq": [
        "Anti-Gay (Male)",
        "Anti-Lesbian (Female)",
        "Anti-Bisexual",
        "Anti-Transgender",
        "Anti-Gender Non-Conforming",
        "Anti-Lesbian, Gay, Bisexual, or Transgender (Mixed Group)",
    ],
    "disability": [
        "Anti-Physical Disability",
        "Anti-Mental Disability",
    ],
}

BIAS_TO_GROUP = {bias: group for group, biases in GROUPS.items() for bias in biases}


def find_csv():
    files = [Path(f) for f in glob.glob("raw/**/*.csv", recursive=True) if "hate" in f.lower()]
    if not files:
        raise SystemExit("No hate crime CSV found.")
    return files[0]


def per_year(counts):
    return [int(counts.get(year, 0)) for year in YEARS]


def main():
    path = find_csv()
    print("Reading", path)

    df = pd.read_csv(path, low_memory=False, na_values=["NULL"])
    df = df[df["data_year"].isin(YEARS)]

    rows = df[["incident_id", "data_year", "ori", "bias_desc"]].copy()
    rows["bias"] = rows["bias_desc"].str.split(";")
    rows = rows.explode("bias")
    rows["group"] = rows["bias"].map(BIAS_TO_GROUP)
    rows = rows[rows["group"].notna()]

    missing = set(BIAS_TO_GROUP) - set(rows["bias"])
    if missing:
        print("Thesecategories never showed up:", sorted(missing))

    info = (
        df.sort_values("data_year")
        .groupby("ori")[["pug_agency_name", "agency_type_name", "state_abbr"]]
        .last()
    )

    agencies = {}
    for ori, incidents in rows.groupby("ori"):
        total = incidents.drop_duplicates("incident_id").groupby("data_year").size()
        by_group = incidents.drop_duplicates(["incident_id", "group"]).groupby(["group", "data_year"]).size()
        found_groups = by_group.index.get_level_values(0)

        groups = {}
        for group in GROUPS:
            if group in found_groups:
                groups[group] = per_year(by_group[group])
            else:
                groups[group] = [0] * len(YEARS)

        agencies[ori] = {
            "name": info.loc[ori, "pug_agency_name"],
            "state": info.loc[ori, "state_abbr"],
            "type": info.loc[ori, "agency_type_name"],
            "total": per_year(total),
            "groups": groups,
        }

    output = {"years": YEARS, "groups": list(GROUPS), "agencies": agencies}

    Path("output").mkdir(exist_ok=True)
    out_path = Path("output/agencies.json")
    out_path.write_text(json.dumps(output, separators=(",", ":")), encoding="utf-8")

    print("Agencies with incidents:", len(agencies))
    print("Incidents counted:", rows["incident_id"].nunique(), "of", df["incident_id"].nunique())
    print("Wrote", out_path, f"({out_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()