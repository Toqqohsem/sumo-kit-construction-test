# Ticket #42: the ten DOSM tables (part of M5a task 11)

Evidence for `kiro-runs/42/`. Real output, 24 Dec 2026.

## What this covers

Task 11 (`.kiro/specs/m5a-population/tasks.md`) fetches twelve sources. This delivery has the **ten Parquet tables** and their `simkit pop inspect` output. It does not finish the task or close #42: see "What is left of #42".

- **Who ran it.** The task is written for Kiro. In the loop its worker is refused `curl` and `wget` (#68, question A), so on 24 Dec 2026 Ahmad told Claude Code in chat to download the data on his laptop, and then to open a PR with the ten tables. Claude Code chose no source: every URL is design section 4's, or the Parquet link on the page that section names.
- **`population_district.parquet` has an `ethnicity` column,** as DOSM publishes it. Ahmad decided on 9 Dec 2026 (M5a OQ-17, on #42) to commit it as published. The import keeps only the `overall` rows, then drops the column (R1.3).

## Differences from the ticket's commands

- **No Docker.** Docker Desktop was not running. So there is no `docker info` output, and `inspect` did not run in the image with `--network none`. It ran on Windows, from the repository root, on `simkit` as it is on `main` at `d0a73a2`, with Python 3.12.10 and pyarrow 26.0.1, the version `sim/requirements.lock` pins. The command makes no network call.
- **Fetched more than once.** The files were first saved outside the repository at 11:12 UTC and copied from there. The script below fetches each one again and compares it with the copy committed here.
- **Line endings.** On Windows `inspect` ends its lines with CRLF. The script removes the CR, so `inspect.txt` is LF. Nothing else in it is changed.

## The checks

The script, run once in Git Bash as `PY=<python> bash check.sh`:

```bash
# Run from the repository root, in Git Bash. PY is a Python 3.12 with pyarrow 26.0.1, pydantic and pyyaml.
export PYTHONPATH=sim PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
S=https://storage.dosm.gov.my O=kiro-runs/42/sources
T="population/population_district:population_district labour/lfs_district:lfs_district
   labour/lfs_state_sex:lfs_state_sex labour/employment_sector:employment_sector
   labour/wages_occupation:wages_occupation hies/hh_income_district:hh_income
   hies/hh_income_state:hh_income hies/hh_income:hh_income
   hies/hh_poverty_district:hh_poverty hies/hh_poverty_state:hh_poverty"
date -u +%FT%TZ
git rev-parse --short origin/main
"$PY" -c 'import sys, pyarrow; print("Python", sys.version.split()[0], "pyarrow", pyarrow.__version__)'
echo "--- 1. file, bytes, SHA-256 here, SHA-256 fetched from DOSM now"
for t in $T; do p=${t%%:*} f=$(basename "${t%%:*}").parquet
  here=$(sha256sum < $O/$f | cut -d' ' -f1)
  there=$(curl -sS --fail --max-time 60 "$S/$p.parquet" | sha256sum | cut -d' ' -f1)
  [ "$here" = "$there" ] && r=same || r=DIFFERENT
  echo "$f $(stat -c %s $O/$f) $here $there $r"; done
echo "--- 2. catalogue page: Parquet links, licence"
for t in $T; do f=$(basename "${t%%:*}")
  page=$(curl -sSL --max-time 60 "https://open.dosm.gov.my/data-catalogue/$f")
  echo "$f |" $(grep -oE "$S/[a-z_/]+\.parquet" <<<"$page" | sort -u) "|" \
    $(grep -oE 'Creative Commons Attribution 4\.0 International License \(CC BY 4\.0\)' <<<"$page" | sort -u); done
echo "--- 3. simkit pop inspect"
rm -f kiro-runs/42/inspect.txt
for t in $T; do f=$(basename "${t%%:*}").parquet
  "$PY" -c 'import sys; from simkit.cli import main; sys.exit(main())' \
    pop inspect --file $O/$f --shape "${t#*:}" > inspect.tmp; code=$?
  tr -d '\r' < inspect.tmp >> kiro-runs/42/inspect.txt; rm inspect.tmp
  echo "$f as ${t#*:}: exit $code"; done
echo "--- 4. inspect.txt in short"
"$PY" -c '
import json
for line in open("kiro-runs/42/inspect.txt", encoding="utf-8"):
    d = json.loads(line)
    print(d["file"], d["rows"], "rows", d["years"][0], "to", d["years"][-1], ",".join(d["columns"]), "drops", d["dropped"])'
```

Its whole output:

```
2026-12-24T11:29:53Z
d0a73a2
Python 3.12.10 pyarrow 26.0.1
--- 1. file, bytes, SHA-256 here, SHA-256 fetched from DOSM now
population_district.parquet 264746 456bca234306c740c523753c62630d409c8713c82cd94b596074a7ca3a024742 456bca234306c740c523753c62630d409c8713c82cd94b596074a7ca3a024742 same
lfs_district.parquet 23276 7a356c0c86280f6c53cfe636834bf23fa780be3b66fa6cc3f7cecfab74c0a895 7a356c0c86280f6c53cfe636834bf23fa780be3b66fa6cc3f7cecfab74c0a895 same
lfs_state_sex.parquet 39916 86f5d3ae0bc78f070f9f93da19863e7ef3e327393b30916d02a29c4e71baf23d 86f5d3ae0bc78f070f9f93da19863e7ef3e327393b30916d02a29c4e71baf23d same
employment_sector.parquet 3635 854d80b58d53fd20ade20c3823a3671b541378a0f6ec2e63f418e65a0ebf6f10 854d80b58d53fd20ade20c3823a3671b541378a0f6ec2e63f418e65a0ebf6f10 same
wages_occupation.parquet 8679 f3530e5abe5ed500df0dea377b00bc8a181e515b660d766a453346dca64ced37 f3530e5abe5ed500df0dea377b00bc8a181e515b660d766a453346dca64ced37 same
hh_income_district.parquet 8093 f43ee8dcf7ae13343483bb19abcdf63e4517126b2b149ea3456670ac75673104 f43ee8dcf7ae13343483bb19abcdf63e4517126b2b149ea3456670ac75673104 same
hh_income_state.parquet 5274 606ad545aa8d0f4b4e590bffa28a84a9fc79091b1bbb0f66e1779ec9c1dc7e8f 606ad545aa8d0f4b4e590bffa28a84a9fc79091b1bbb0f66e1779ec9c1dc7e8f same
hh_income.parquet 2535 242b10795ba4eeb77f0eb01db447662199886c97d078389cbfb8eae1d05d4c81 242b10795ba4eeb77f0eb01db447662199886c97d078389cbfb8eae1d05d4c81 same
hh_poverty_district.parquet 7217 9e9269ad507395eb2bb0be58855641b45ca106fb5ae2dab91fc258a598f42e4e 9e9269ad507395eb2bb0be58855641b45ca106fb5ae2dab91fc258a598f42e4e same
hh_poverty_state.parquet 5666 af3fd822ba0fcecce1a74c990e061ffcff35555605125f3b1e33338fe4e2d9c7 af3fd822ba0fcecce1a74c990e061ffcff35555605125f3b1e33338fe4e2d9c7 same
--- 2. catalogue page: Parquet links, licence
population_district | https://storage.dosm.gov.my/population/population_district.parquet https://storage.dosm.gov.my/population/population_district_latest.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
lfs_district | https://storage.dosm.gov.my/labour/lfs_district.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
lfs_state_sex | https://storage.dosm.gov.my/labour/lfs_state_sex.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
employment_sector | https://storage.dosm.gov.my/labour/employment_sector.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
wages_occupation | https://storage.dosm.gov.my/labour/wages_occupation.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
hh_income_district | https://storage.dosm.gov.my/hies/hh_income_district.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
hh_income_state | https://storage.dosm.gov.my/hies/hh_income_state.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
hh_income | https://storage.dosm.gov.my/hies/hh_income.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
hh_poverty_district | https://storage.dosm.gov.my/hies/hh_poverty_district.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
hh_poverty_state | https://storage.dosm.gov.my/hies/hh_poverty_state.parquet | Creative Commons Attribution 4.0 International License (CC BY 4.0)
--- 3. simkit pop inspect
population_district.parquet as population_district: exit 0
lfs_district.parquet as lfs_district: exit 0
lfs_state_sex.parquet as lfs_state_sex: exit 0
employment_sector.parquet as employment_sector: exit 0
wages_occupation.parquet as wages_occupation: exit 0
hh_income_district.parquet as hh_income: exit 0
hh_income_state.parquet as hh_income: exit 0
hh_income.parquet as hh_income: exit 0
hh_poverty_district.parquet as hh_poverty: exit 0
hh_poverty_state.parquet as hh_poverty: exit 0
--- 4. inspect.txt in short
population_district.parquet 451668 rows 2020 to 2026 age,date,district,ethnicity,population,sex,state drops ['ethnicity']
lfs_district.parquet 1116 rows 2018 to 2024 date,district,ep_ratio,lf,lf_employed,lf_outside,lf_unemployed,p_rate,state,u_rate drops []
lfs_state_sex.parquet 1908 rows 1982 to 2025 date,ep_ratio,lf,lf_employed,lf_outside,lf_unemployed,p_rate,sex,state,u_rate drops []
employment_sector.parquet 225 rows 2001 to 2025 date,proportion,sector,sex drops []
wages_occupation.parquet 480 rows 2010 to 2025 date,occupation,recipients,sex,wages_mean,wages_median drops []
hh_income_district.parquet 480 rows 2019 to 2024 date,district,income_mean,income_median,state drops []
hh_income_state.parquet 319 rows 1970 to 2024 date,income_mean,income_median,state drops []
hh_income.parquet 22 rows 1970 to 2024 date,income_mean,income_median drops []
hh_poverty_district.parquet 480 rows 2019 to 2024 date,district,poverty_absolute,poverty_relative,state drops []
hh_poverty_state.parquet 310 rows 1970 to 2024 date,poverty_absolute,poverty_hardcore,poverty_relative,state drops []
```

The four links the spec leaves to the pages (`lfs_state_sex`, `hh_income_state`, `hh_income`, `hh_poverty_state`) are the ones used. `population_district`'s page also offers `population_district_latest.parquet`; design section 4 names the full file, so that one was fetched. The credit CC BY 4.0 asks for is in `kiro-runs/42/ATTRIBUTION.txt`.

## Extra check: the Klang Valley rows

Not asked for by the ticket. For each district in `scenarios/population/klang-valley.yaml`, it counts the rows in the table, year and spelling those settings name, with the state table where the settings say so. A missing one would print `MISSING`; none did. It leaves out `vehicles` and `household_size`, whose sources are not here yet.

```
persons 2024 rows found: Gombak=399; Ulu Langat=399; Klang=399; Kuala Langat=399; W.P. Kuala Lumpur=399; Petaling=399; W.P. Putrajaya=399; Sepang=399
labour 2024 rows found: Gombak=1; Ulu Langat=1; Klang=1; Kuala Langat=1; W.P. Kuala Lumpur=3; Petaling=1; W.P. Putrajaya=3; Sepang=1
income 2024 rows found: Gombak=1; Ulu Langat=1; Klang=1; Kuala Langat=1; W.P. Kuala Lumpur=1; Petaling=1; W.P. Putrajaya=1; Sepang=1
poverty 2024 rows found: Gombak=1; Ulu Langat=1; Klang=1; Kuala Langat=1; W.P. Kuala Lumpur=1; Petaling=1; W.P. Putrajaya=1; Sepang=1
sector employment_sector 2024 rows found: 9
occupation wages_occupation 2024 rows found: 30
national_income hh_income 2024 rows found: 1
```

The script, run from the repository root with the same Python:

```python
import sys, yaml, pyarrow.parquet as pq
cfg = yaml.safe_load(open("scenarios/population/klang-valley.yaml", encoding="utf-8")); A = cfg["attributes"]
T = {}
def tab(s): return T.setdefault(s, pq.read_table(f"kiro-runs/42/sources/{s}.parquet").to_pylist())
for attr in ("persons", "labour", "income", "poverty"):
    a = A[attr]; ok = []
    for d in cfg["districts"]:
        st = attr in d.get("state_tables", []); src = a["state_source"] if st else a["source"]
        key, val = ("state", d["state"]) if st else ("district", d["names"].get(src, d["names"]["default"]))
        n = sum(r[key] == val and r["date"].year == a["year"] for r in tab(src)); ok.append(f"{val}={n}")
        if not n: print("MISSING", attr, src, a["year"], val)
    print(attr, a["year"], "rows found:", "; ".join(ok))
for attr in ("sector", "occupation", "national_income"):
    a = A[attr]; print(attr, a["source"], a["year"], "rows found:", sum(r["date"].year == a["year"] for r in tab(a["source"])))
```

## Found while looking, not committed

Task 11 also asks the worker to report any occupation by industry table, and any labour-force table by age at district or state level, that it finds in the Labour Force Survey report. #76 proposes adding occupation by state.

DOSM's [time-series page](https://www.dosm.gov.my/portal-main/time-series) has these state tables under "Labour Force Survey (LFS) Time Series Statistics by State, 1982 - 2025", as Excel and PDF. They cover Malaysia and each state, both sexes together. Some series start later: Putrajaya's in 2011.

| Table | Excel file under `https://www.dosm.gov.my/admin/images/icon/` |
| --- | --- |
| Labour force by age group (Table 4) | `contentdoc_excel_20261105152649.xlsx` |
| Employed persons by age group (Table 9) | `contentdoc_excel_20261105153122.xlsx` |
| Employed persons by occupation (Table 11) | `contentdoc_excel_20261105153257.xlsx` |
| Employed persons by industry (Table 12) | `contentdoc_excel_20261105153335.xlsx` |

No occupation by industry table and no district table was seen on that page. Whether M5a uses any of these in place of D9, D10 or OQ-18's default is Ahmad's decision.

## Reuse terms, for Ahmad

This repository is public, so committing a file publishes it.

- **The ten tables here:** CC BY 4.0, as each page states.
- **DOSM's site as a whole:** its [Term of Use](https://www.dosm.gov.my/portal-main/article/term-of-use) allows copying, publishing, adapting and commercial use of the data on the portal, if the source is named. It is subject to the [Government Open Data Terms of Use 1.0](https://www.dosm.gov.my/assets/img/article/Terms-of-Use-Government-Open-Data-1-Appendix-B.pdf), which also asks for a link to those terms.
- **The state labour tables:** the files opened state no terms of their own.
- **The Basic Amenities Survey Report 2024:** its page 2 says the opposite of the site: "All rights reserved", and no reproduction or storage in a database without DOSM's written permission.

**Question for Ahmad:** do the site's terms cover the state labour tables, and the figures and PDF pages of the Amenities report? Until he answers, none of these is committed.

## What is left of #42

- **Table 3.8, cars and motorcycles by district.** Downloaded, not transcribed; it waits for the question above, because task 11 also commits the PDF pages read. Both files are under `https://www.dosm.gov.my/uploads/release-content/`:

  | File | Bytes | SHA-256 |
  | --- | --- | --- |
  | `file_20260330112356.xlsx` | 1065281 | `f995890dd2dd7e1b798869b675f23a9493ea6ec1aeb89b08f517554946c1631a` |
  | `file_20260330113350.pdf` | 5158281 | `ff1e2fd64146da3f0daa2c3f6baa363e0e884398ec099b098dbfcaa0500b790d` |

- **Average household size by district (Census 2020, OQ-15).** The release page sends readers to the eStatistik portal for the full publication, and its links there include a sign-in page. Not downloaded. A possible lead: Table 3 of DOSM's *Special Report: Living Quarters* (`file_20260423103829.pdf`, same folder) gives 2020 households and population by administrative district. It prints no average, so using it would change the spec.
- **The search of the annual Labour Force Survey report.** That report was not read.
- **The run in the image.** `docker info`, and `inspect` under `docker run --network none`.

Tasks 12 to 14 still wait: `check-sources` refuses the settings until the two transcribed tables are pinned too.
