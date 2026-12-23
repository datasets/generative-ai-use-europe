"""Build data/*.csv from archive/isoc_ai_iaiu.csv and archive/isoc_ai_iaiuxr.csv (Eurostat).
    python3 scripts/build.py        (standard library only)

use.csv: one row per year, country and group of people, with the share using generative AI and what for.
reasons.csv: same rows, with the reasons given by internet users who had not used it.
latest.csv: one row per country, newest year against the year before, and the newest year by age.
Percentages are copied exactly as published. A figure Eurostat withholds stays blank.

`low_reliability` is Eurostat's flag "u" (fewer than 50 people behind the figure). The purposes have their own
column because Eurostat judges them by the number of users asked, not the number of people. `doubtful` is ours:
it marks a country and year where two answers look swapped at source, by the rules in swapped_purposes() and
swapped_reasons().

Stops if columns, codes or flags change, a key repeats, a purpose exceeds overall use, a total falls outside
the range of its groups, the EU average falls outside its members, or an EU country is missing.
"""
import csv, pathlib
from decimal import Decimal

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLUMNS = "DATAFLOW,LAST UPDATE,freq,ind_type,indic_is,unit,geo,TIME_PERIOD,OBS_VALUE,OBS_FLAG,CONF_STATUS".split(",")
EU = {"AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "HR": "Croatia", "CY": "Cyprus", "CZ": "Czechia",
      "DK": "Denmark", "EE": "Estonia", "FI": "Finland", "FR": "France", "DE": "Germany", "EL": "Greece",
      "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LV": "Latvia", "LT": "Lithuania", "LU": "Luxembourg",
      "MT": "Malta", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SK": "Slovakia",
      "SI": "Slovenia", "ES": "Spain", "SE": "Sweden"}
OTHER = {"AL": "Albania", "BA": "Bosnia and Herzegovina", "IS": "Iceland", "ME": "Montenegro",
         "MK": "North Macedonia", "NO": "Norway", "RS": "Serbia", "CH": "Switzerland", "TR": "Türkiye"}
AVG = "EU27_2020"
PLACES = {AVG: "EU average", **EU, **OTHER}
ISO = {AVG: "EU", "EL": "GR"}        # Eurostat's codes that differ from ISO
SKIP = {"EA"}                        # euro area average, left out
GROUPS = {
    "IND_TOTAL": ("Everyone", "Aged 16 to 74"),
    "Y16_24": ("Age", "16 to 24"), "Y25_34": ("Age", "25 to 34"), "Y35_44": ("Age", "35 to 44"),
    "Y45_54": ("Age", "45 to 54"), "Y55_64": ("Age", "55 to 64"), "Y65_74": ("Age", "65 to 74"),
    "Y75_89": ("Age", "75 to 89"),
    "F_Y16_74": ("Sex", "Women"), "M_Y16_74": ("Sex", "Men"),
    "I0_2": ("Education", "Low"), "I3_4": ("Education", "Medium"), "I5_8": ("Education", "High"),
    "SAL_SELF_FAM": ("Work status", "In work"), "UNE": ("Work status", "Unemployed"),
    "STUD": ("Work status", "Student"), "RETIR_OTHER": ("Work status", "Retired or not working"),
    "ISCO0_5": ("Occupation", "Non-manual"), "ISCO6_9": ("Occupation", "Manual"),
    "IND_DEG1": ("Area", "Cities"), "IND_DEG2": ("Area", "Towns and suburbs"), "IND_DEG3": ("Area", "Rural areas"),
}
AGES = ["Y16_24", "Y25_34", "Y35_44", "Y45_54", "Y55_64", "Y65_74"]
USE = {"I_IUAI": "any_use", "I_IUAIPR": "private", "I_IUAIWP": "work", "I_IUAIFE": "study"}
WHY = {"I_IUAIX_NUNN": "no_need", "I_IUAIX_NUUNK": "did_not_know_they_existed", "I_IUAIX_NUUSE": "did_not_know_how",
       "I_IUAIX_NUSEC": "privacy_or_security", "I_IUAIX_NUETH": "ethics", "I_IUAIX_NUOTH": "other"}


def stop(msg):
    raise SystemExit(f"build: {msg}")


def read(name, unit, measures):
    """{(year, geo, group): {column: value text}}, and the set of (key, column) Eurostat flags as unreliable."""
    out, unreliable = {}, set()
    with open(ROOT / "archive" / name, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            stop(f"{name}: columns changed: {reader.fieldnames}")
        for r in reader:
            geo, group, year, value = r["geo"], r["ind_type"], r["TIME_PERIOD"], r["OBS_VALUE"].strip()
            if geo in SKIP:
                continue
            if geo not in PLACES or group not in GROUPS or r["indic_is"] not in measures or r["unit"] != unit:
                stop(f"{name}: unexpected row: {r}")
            if set(r["OBS_FLAG"]) - set("bu") or r["CONF_STATUS"] or not (year.isdigit() and int(year) >= 2025):
                stop(f"{name}: unexpected flag or year: {r}")
            if value and not Decimal(0) <= Decimal(value) <= Decimal(100):
                stop(f"{name}: not a percentage: {r}")
            if not value and "u" not in r["OBS_FLAG"]:
                stop(f"{name}: blank without a reason: {r}")
            key, col = (year, geo, group), measures[r["indic_is"]]
            if col in out.setdefault(key, {}):
                stop(f"{name}: {key} {col} appears twice")
            out[key][col] = value
            if "u" in r["OBS_FLAG"]:
                unreliable.add((key, col))
    return out, unreliable


def num(table, year, geo, group, col):
    v = table.get((year, geo, group), {}).get(col)
    return Decimal(v) if v else None


use, use_u = read("isoc_ai_iaiu.csv", "PC_IND", USE)
why, why_u = read("isoc_ai_iaiuxr.csv", "PC_IND_IUAIX", WHY)
YEARS = sorted({k[0] for k in use})
LAST = YEARS[-1]
if YEARS != [str(y) for y in range(2025, int(LAST) + 1)] or sorted({k[0] for k in why}) != YEARS:
    stop(f"years missing or different between the tables: {YEARS}")

SLACK = Decimal("0.02")
for (year, geo, group), row in use.items():
    if row.get("any_use"):
        for col in ("private", "work", "study"):
            if row.get(col) and Decimal(row[col]) > Decimal(row["any_use"]) + SLACK:
                stop(f"{year} {geo} {group}: {col} is above overall use")
for year in YEARS:
    members = [num(use, year, g, "IND_TOTAL", "any_use") for g in EU]
    if None in members:
        stop(f"{year}: no figure for {[EU[g] for g, m in zip(EU, members) if m is None]}")
    if not min(members) <= num(use, year, AVG, "IND_TOTAL", "any_use") <= max(members):
        stop(f"{year}: the EU average falls outside its members")
    for geo in PLACES:
        total = num(use, year, geo, "IND_TOTAL", "any_use")
        for parts in (AGES, ["F_Y16_74", "M_Y16_74"], ["I0_2", "I3_4", "I5_8"]):
            known = [v for v in (num(use, year, geo, p, "any_use") for p in parts) if v is not None]
            if total is not None and len(known) == len(parts) and not min(known) - SLACK <= total <= max(known) + SLACK:
                stop(f"{year} {geo}: the total {total} falls outside its groups {known}")


def swapped_purposes(year, geo):
    """People who are retired or not working say they used it for work more often than privately."""
    work, private = (num(use, year, geo, "RETIR_OTHER", c) for c in ("work", "private"))
    return work is not None and private is not None and work > private


def swapped_reasons(year, geo):
    """More highly educated internet users say they had never heard of it, or didn't know how, than had no need."""
    need, unknown, how = (num(why, year, geo, "I5_8", c) for c in ("no_need", "did_not_know_they_existed", "did_not_know_how"))
    return None not in (need, unknown, how) and max(unknown, how) > need


def write(name, header, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def low(key, row, cols, unreliable):
    seen = {(key, c) in unreliable for c in cols if c in row}
    if len(seen) > 1:
        stop(f"{key}: reliability flag differs between {cols}")
    return flag(seen == {True})


def flag(x):
    return "true" if x else "false"


KEY = ["year", "country", "country_code", "breakdown", "group"]
(ROOT / "data").mkdir(exist_ok=True)
FLAGS_USE = {"low_reliability": ["any_use"], "purposes_low_reliability": ["private", "work", "study"]}
FLAGS_WHY = {"low_reliability": list(WHY.values())}
for name, table, unreliable, measures, flags, swapped in (
        ("use.csv", use, use_u, USE, FLAGS_USE, swapped_purposes),
        ("reasons.csv", why, why_u, WHY, FLAGS_WHY, swapped_reasons)):
    cols, rows = list(measures.values()), []
    for year in YEARS:
        for geo in PLACES:
            odd = swapped(year, geo)
            if odd:
                print(f"note: {name}: {PLACES[geo]} {year} marked doubtful")
            for group in GROUPS:
                row = table.get((year, geo, group))
                if row:
                    rows.append([year, PLACES[geo], ISO.get(geo, geo), *GROUPS[group], *(row.get(c, "") for c in cols),
                                 *(low((year, geo, group), row, c, unreliable) for c in flags.values()), flag(odd)])
    write(name, KEY + cols + list(flags) + ["doubtful"], rows)

rows = []
for geo in PLACES:
    known = [y for y in YEARS if num(use, y, geo, "IND_TOTAL", "any_use") is not None]
    if not known:
        continue
    year = known[-1]
    now = num(use, year, geo, "IND_TOTAL", "any_use")
    before = num(use, str(int(year) - 1), geo, "IND_TOTAL", "any_use")
    rows.append([PLACES[geo], ISO.get(geo, geo), "EU average" if geo == AVG else "EU member" if geo in EU else "Outside the EU",
                 year, now, "" if before is None else before, "" if before is None else now - before,
                 *(use.get((year, geo, a), {}).get("any_use", "") for a in AGES)])
write("latest.csv", ["country", "country_code", "membership", "year", "any_use", "any_use_year_earlier", "change_points"]
      + ["age_" + GROUPS[a][1].replace(" ", "_") for a in AGES], rows)
print(f"latest year {LAST}")
