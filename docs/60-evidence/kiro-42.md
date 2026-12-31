# Ticket #42: the twelve DOSM sources (M5a task 11)

Evidence for `kiro-runs/42/`. Real output, 24 Dec 2026.

## What this covers

Task 11 (`.kiro/specs/m5a-population/tasks.md`) fetches twelve sources. All twelve are here, in three deliveries: the **ten Parquet tables** with their `simkit pop inspect` output (PR #77), the **car and motorcycle figures** for the eight Klang Valley districts (PR #78), and their **average household size**. Two checks of the ticket are still to do: see "What is left of #42".

- **Who ran it.** The task is written for Kiro. In the loop its worker is refused `curl` and `wget` (#68, question A), so on 24 Dec 2026 Ahmad told Claude Code in chat to download the data on his laptop, to open a PR with the ten tables, and then to add the figures. Claude Code chose no source: the first eleven are design section 4's, or the Parquet link on the page that section names, and Ahmad chose the twelfth (OQ-15, below).
- **`population_district.parquet` has an `ethnicity` column,** as DOSM publishes it. Ahmad decided on 9 Dec 2026 (M5a OQ-17, on #42) to commit it as published. The import keeps only the `overall` rows, then drops the column (R1.3).

## Differences from the ticket's commands

- **No Docker.** Docker Desktop was not running. So there is no `docker info` output, and `inspect` did not run in the image with `--network none`. It ran on Windows, from the repository root, on `simkit` as it is on `main` at `d0a73a2`, with Python 3.12.10 and pyarrow 26.0.1, the version `sim/requirements.lock` pins. The command makes no network call.
- **Fetched more than once.** The files were first saved outside the repository at 11:12 UTC and copied from there. The script below fetches each one again and compares it with the copy committed here.
- **Line endings.** On Windows `inspect` ends its lines with CRLF. The script removes the CR, so `inspect.txt` is LF. Nothing else in it is changed.
- **No PDF pages.** Task 11 also commits the PDF pages read. Ahmad chose on 24 Dec 2026 to add the figures only, crediting DOSM, without the pages (see "Reuse terms"). The report's hash and page numbers stand in for them.

## The ten tables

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

## Cars and motorcycles: Table 3.8

`kiro-runs/42/sources/amenities_2024_t3_8.csv` has the two shares design section 4 names, for the eight districts of `scenarios/population/klang-valley.yaml`, as DOSM spells them. Table 3.8 is "Percentage of households by selected household equipment owned, state and administrative district, Malaysia, 2024". The other districts are not transcribed: the settings do not use them.

- **The values are the printed ones,** to one decimal, from pages 86 and 88 of the report (pages 98 and 100 of the PDF file). The Excel file holds more decimals for the Selangor districts and shows one.
- **Checked twice.** The script reads both files, rounds the Excel value to the one decimal it shows, and stops on any difference from the PDF's text. Claude Code also read the two pages as images: the car column is first and the motorcycle/scooter column second, and all 16 values agree.
- **"Motorcycle" includes scooters,** as DOSM's column does.
- **What `requirements.md` asks task 11 to confirm about this table:**
  - Citizen households only: confirmed. The report's notes on pages 17 and 18 of the PDF file say "Data are based on households of Malaysian citizens". The pages with Table 3.8 do not repeat it. M5a applies the shares to every household (OQ-12).
  - Ownership of at least one: not stated. A text search of the report found no definition.
  - No counts per household: confirmed. The table has percentages only.
- **A name to correct in task 12.** Design section 4 and `sources.yaml` call the Excel table "Table 3". In the workbook it is sheet `3.8`, titled Table 3.8.

Both files are under `https://www.dosm.gov.my/uploads/release-content/`. Their sizes and hashes are the first two lines of the output:

```
file_20260330112356.xlsx 1065281 bytes f995890dd2dd7e1b798869b675f23a9493ea6ec1aeb89b08f517554946c1631a
file_20260330113350.pdf 5158281 bytes ff1e2fd64146da3f0daa2c3f6baa363e0e884398ec099b098dbfcaa0500b790d
Excel columns: ['Administrative district', 'Car', 'Motorcycle/ scooter']
PDF page 98 has the printed number ['86']
PDF page 100 has the printed number ['88']
Gombak: Excel [97.70262325208475, 76.3437590519508] shown as ('97.7', '76.3'), printed ('97.7', '76.3'), same
Ulu Langat: Excel [99.48423832928053, 74.57866825753086] shown as ('99.5', '74.6'), printed ('99.5', '74.6'), same
Klang: Excel [96.7195584360936, 79.54220133876927] shown as ('96.7', '79.5'), printed ('96.7', '79.5'), same
Kuala Langat: Excel [98.90410142215593, 85.02651171229515] shown as ('98.9', '85.0'), printed ('98.9', '85.0'), same
Kuala Lumpur: Excel [97.9, 62.3] shown as ('97.9', '62.3'), printed ('97.9', '62.3'), same
Petaling: Excel [97.59862778730738, 66.78101772441552] shown as ('97.6', '66.8'), printed ('97.6', '66.8'), same
Putrajaya: Excel [99.6, 62] shown as ('99.6', '62.0'), printed ('99.6', '62.0'), same
Sepang: Excel [98.76779850496062, 82.93567367347548] shown as ('98.8', '82.9'), printed ('98.8', '82.9'), same
wrote kiro-runs/42/sources/amenities_2024_t3_8.csv 16 rows f0664163b1b9c8ae6577b9f54bb1333c5e9b2c51ac153dfe3781a7842bf493c6
```

The script, run as `python transcribe.py <folder with the two files>` with openpyxl 3.1.5 and pypdf 7.4.2:

```python
# python transcribe.py <folder with the two DOSM files>, from the repository root; needs openpyxl, pypdf, pyyaml
import hashlib, re, sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
import openpyxl, yaml
from pypdf import PdfReader

src, out = Path(sys.argv[1]), Path("kiro-runs/42/sources/amenities_2024_t3_8.csv")
xlsx, pdf = src / "file_20260330112356.xlsx", src / "file_20260330113350.pdf"
for f in (xlsx, pdf):
    print(f.name, f.stat().st_size, "bytes", hashlib.sha256(f.read_bytes()).hexdigest())
settings = yaml.safe_load(open("scenarios/population/klang-valley.yaml", encoding="utf-8"))
names = [d["names"].get("amenities_2024_t3_8", d["names"]["default"]) for d in settings["districts"]]

sheet = openpyxl.load_workbook(xlsx, data_only=True)["3.8"]
rows = [[c.value for c in r if c.value is not None] for r in sheet.iter_rows()]
rows = [r for r in rows if r]
print("Excel columns:", next(r for r in rows if r[0] == "Administrative district")[:3])
reader = PdfReader(pdf)
printed = {}
for page in (98, 100):  # the pages printed 86 and 88
    text = reader.pages[page - 1].extract_text()
    print("PDF page", page, "has the printed number", re.findall(r"(?m)^\s*(\d+)\s*$", text))
    for line in text.split("\n"):
        m = re.match(r"\s*(\D+?)\s+([\d.]+) ([\d.]+) [\d.]+ [\d.]+ [\d.]+\s*$", line)
        if m:
            printed[m[1]] = (m[2], m[3])
lines = ["district,measure,value,unit"]
for name in names:
    found = [r for r in rows if str(r[0]).strip() == name]
    assert len(found) == 1, (name, found)
    shown = tuple(str(Decimal(str(v)).quantize(Decimal("0.1"), ROUND_HALF_UP)) for v in found[0][1:3])
    print(f"{name}: Excel {found[0][1:3]} shown as {shown}, printed {printed[name]}, {'same' if shown == printed[name] else 'DIFFERENT'}")
    assert shown == printed[name]
    for measure, value in zip(("households_owning_car", "households_owning_motorcycle"), printed[name]):
        lines.append(f"{name},{measure},{value},percent_of_households")
out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("wrote", out.as_posix(), len(lines) - 1, "rows", hashlib.sha256(out.read_bytes()).hexdigest())
```

`simkit pop inspect --file kiro-runs/42/sources/amenities_2024_t3_8.csv --shape transcribed`, called as in the script above for the ten tables, gave `exit 0` and:

```
{"columns":["district","measure","unit","value"],"district":["Gombak","Klang","Kuala Langat","Kuala Lumpur","Petaling","Putrajaya","Sepang","Ulu Langat"],"dropped":[],"file":"amenities_2024_t3_8.csv","measure":["households_owning_car","households_owning_motorcycle"],"rows":16,"sha256":"f0664163b1b9c8ae6577b9f54bb1333c5e9b2c51ac153dfe3781a7842bf493c6"}
```

`inspect.txt` stays as the ticket defines it, with the ten Parquet tables only. `kiro-runs/42/.gitattributes` keeps the CSV's line endings (LF) on every checkout, so the hash holds when task 12 pins it.

## Average household size: the Living Quarters report

`kiro-runs/42/sources/living_quarters_2020_t3.csv` has one average for each of the eight districts.

- **Why this source.** The spec's first default for OQ-15, the Census 2020 *Key Findings: Administrative District*, is only on DOSM's eStatistik portal, and Ahmad could not get it. On 24 Dec 2026 he was asked in chat "Use the Living Quarters counts for household size?", with DOSM's Kawasanku dashboard as the alternative, and answered "Yes, use them".
- **The document.** DOSM, [*Special Report: Living Quarters Malaysia*](https://www.dosm.gov.my/uploads/release-content/file_20260423103829.pdf), April 2026, Table 3: "Number of living quarters, household and population by type of living quarters, administrative district and state, Malaysia, 2010 and 2020". Its data are from Census 2020.
- **Worked out, not printed.** The report prints no average by district. Each value is the population divided by the households of the district's "Housing unit" row for 2020, rounded half up to four decimals. That row leaves out collective living quarters, such as hostels.
- **Checked.** For each district the script checks that housing units, collective quarters and places not meant for living add up to the district's own row, in all six columns. Claude Code also read the eight pairs of rows, with the column headings, as images of the pages: the same counts, in the 2020 columns.

```
file_20260423103829.pdf 26641852 bytes 05b27ba13afc1a5a8be86ec61c4c487513ee2437c8d44eb92fd0264b13cb53ff
Gombak: PDF page 239, printed ['223']: 918,153 people / 216,404 households = 4.2428 (the three groups add up to the district's row)
Ulu Langat: PDF page 242, printed ['226']: 1,352,569 people / 372,782 households = 3.6283 (the three groups add up to the district's row)
Klang: PDF page 239, printed ['223']: 1,057,932 people / 260,159 households = 4.0665 (the three groups add up to the district's row)
Kuala Langat: PDF page 240, printed ['224']: 294,018 people / 78,928 households = 3.7251 (the three groups add up to the district's row)
W.P. KUALA LUMPUR: PDF page 283, printed ['267']: 1,867,307 people / 562,225 households = 3.3213 (the three groups add up to the district's row)
Petaling: PDF page 241, printed ['225']: 2,245,019 people / 597,067 households = 3.7601 (the three groups add up to the district's row)
W.P. PUTRAJAYA: PDF page 284, printed ['268']: 108,196 people / 29,398 households = 3.6804 (the three groups add up to the district's row)
Sepang: PDF page 242, printed ['226']: 299,926 people / 95,467 households = 3.1417 (the three groups add up to the district's row)
wrote kiro-runs/42/sources/living_quarters_2020_t3.csv 8 rows add66d7541503609aa49d9bdde860bddeed9bfd9559e78d6dbc4f4914a173002
```

The script, run as `python household_size.py <the PDF>` with pypdfium2 5.16.0:

```python
# python household_size.py <DOSM's report, PDF>, from the repository root; needs pypdfium2
import hashlib, re, sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
import pypdfium2

pdf, out = Path(sys.argv[1]), Path("kiro-runs/42/sources/living_quarters_2020_t3.csv")
print(pdf.name, pdf.stat().st_size, "bytes", hashlib.sha256(pdf.read_bytes()).hexdigest())
document = pypdfium2.PdfDocument(pdf)
# district as printed: the page of the PDF file it is on
places = {"Gombak": 239, "Ulu Langat": 242, "Klang": 239, "Kuala Langat": 240, "W.P. KUALA LUMPUR": 283,
          "Petaling": 241, "W.P. PUTRAJAYA": 284, "Sepang": 242}
ROW = re.compile(r"^(.*?)\s*((?:(?:[\d,]+|-)\s+){5}(?:[\d,]+|-))$")


def rows(first):
    """The table's rows from a page on, over the page break: (label, [2010: quarters, households, people; 2020: ...])."""
    label = ""
    for n in (first, first + 1):
        if n > 284:  # Table 3 ends on page 284
            return
        for line in document[n - 1].get_textpage().get_text_range().splitlines():
            line = line.strip()
            m = ROW.match(line)
            if m:
                yield m[1] or label, [int(x.replace(",", "")) if x != "-" else 0 for x in m[2].split()]
            elif line:
                label = line


lines = ["district,measure,value,unit"]
for name, page in places.items():
    footer = re.findall(r"(?m)^\s*(\d{3})\s*$", document[page - 1].get_textpage().get_text_range())
    table = rows(page)
    total = next(v for label, v in table if label == name)
    label, housing = next(table)
    assert label == "Housing unit", label
    parts = {}
    for label, v in table:  # the other two groups of living quarters, before the next district
        if label in ("Collective living quarters", "used as such on Census Day"):
            parts[label] = v
        if len(parts) == 2:
            break
    collective, other = parts["Collective living quarters"], parts["used as such on Census Day"]
    assert all(total[i] == housing[i] + collective[i] + other[i] for i in range(6)), (name, total, housing, parts)
    households, people = housing[4], housing[5]
    size = (Decimal(people) / households).quantize(Decimal("0.0001"), ROUND_HALF_UP)
    print(f"{name}: PDF page {page}, printed {footer}: {people:,} people / {households:,} households = {size}"
          " (the three groups add up to the district's row)")
    lines.append(f"{name},average_household_size,{size},persons")
out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("wrote", out.as_posix(), len(lines) - 1, "rows", hashlib.sha256(out.read_bytes()).hexdigest())
```

`simkit pop inspect --file kiro-runs/42/sources/living_quarters_2020_t3.csv --shape transcribed`, called as for the ten tables, gave `exit 0` and:

```
{"columns":["district","measure","unit","value"],"district":["Gombak","Klang","Kuala Langat","Petaling","Sepang","Ulu Langat","W.P. KUALA LUMPUR","W.P. PUTRAJAYA"],"dropped":[],"file":"living_quarters_2020_t3.csv","measure":["average_household_size"],"rows":8,"sha256":"add66d7541503609aa49d9bdde860bddeed9bfd9559e78d6dbc4f4914a173002"}
```

### How it compares with what DOSM published

The two candidates, against the averages DOSM printed from the same census, rounded to one decimal:

```
states, housing units: equal to the printed average in 9 of 16; largest gap 0.19; not equal: ['Johor', 'Melaka', 'Negeri Sembilan', 'Pahang', 'Perak', 'Perlis', 'Sarawak']
states, Kawasanku: equal to the printed average in 4 of 16; largest gap 0.34; not equal: ['Johor', 'Kedah', 'Kelantan', 'Melaka', 'Negeri Sembilan', 'Pahang', 'Pulau Pinang', 'Perak', 'Perlis', 'Sarawak', 'W.P. Kuala Lumpur', 'W.P. Labuan']
places, housing units: equal to the printed average in 6 of 6; largest gap 0.05; not equal: []
places, Kawasanku: equal to the printed average in 5 of 6; largest gap 0.05; not equal: ['Sandakan']
Kawasanku equals the report's average over all living quarters in 158 of 158 districts; not found under the same name: ['Manjung', 'Hulu Perak']
```

- **Selangor, Kuala Lumpur and Putrajaya,** the three this project uses, are equal for housing units. Kawasanku gives 3.5 for Kuala Lumpur, where DOSM printed 3.3.
- **It is not DOSM's own figure everywhere.** Seven other states differ, by 0.2 at most, so DOSM's definition is close to "housing units" and not the same.
- **Too many households, slightly.** M5a divides every person by this average, and the population includes people in collective quarters (OQ-3). On the census's own counts that gives 1.1% more households than the census found over the eight districts together, from 1.1% fewer in Petaling to 4.1% more in Kuala Lumpur. Against the census's households in housing units alone, which the average describes, it gives 3.9% more over the eight, and at most 8.4%, in Sepang. Kawasanku's average would give the census's household count, with households that include those people.

The script, run as `python compare.py <the PDF> <saved page> <saved page> <printed.json>`. The two saved pages are `https://open.dosm.gov.my/dashboard/kawasanku/Selangor/district/Petaling` and `https://open.dosm.gov.my/dashboard/kawasanku/W.P.%20Kuala%20Lumpur`, fetched on 24 Dec 2026. `printed.json` holds the averages DOSM printed, typed by hand and not committed: 16 states from the [Census 2020 Key Findings](https://www.dosm.gov.my/uploads/publications/20221020150523.pdf), page 29 (its Chart 8), and the six places the [district release's page](https://www.dosm.gov.my/portal-main/release-content/key-findings-population-and-housing-census-of-malaysia-2020-administrative-district) names.

```python
# python compare.py <DOSM's report, PDF> <Kawasanku page of a district> <Kawasanku page of a state> <printed.json>
# printed.json: {"states": {name: "average"}, "places": {name: "average"}}, typed by hand; needs pypdfium2
import json, re, sys
from decimal import ROUND_HALF_UP, Decimal
import pypdfium2

ROW = re.compile(r"^(.*?)\s*((?:(?:[\d,]+|-)\s+){5}(?:[\d,]+|-))$")

printed_averages = json.load(open(sys.argv[4], encoding="utf-8"))
report, label, last = {}, "", None
document = pypdfium2.PdfDocument(sys.argv[1])
for page in range(191, 285):
    for line in document[page - 1].get_textpage().get_text_range().splitlines():
        m = ROW.match(line.strip())
        if not m:
            label = line.strip() or label
            continue
        name, v = m[1] or label, [Decimal(x.replace(",", "")) if x != "-" else Decimal(0) for x in m[2].split()]
        if name == "Housing unit" and last:
            report.setdefault(last[0].lower(), (v[5] / v[4], last[1][5] / last[1][4]))  # housing units, all quarters
        last = (name, v)


def kawasanku(path):
    page = json.loads(re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', open(path, encoding="utf-8").read(), re.S)[1])
    found, todo = {}, [page["props"]["pageProps"]["jitterplot"]]
    while todo:
        o = todo.pop()
        if isinstance(o, dict) and o.get("key") == "household_size":
            found.update({r["area"]: Decimal(repr(r["tooltip"])) for r in o["data"]})
        todo += list(o.values()) if isinstance(o, dict) else o if isinstance(o, list) else []
    return found


def one(x):
    return str(x.quantize(Decimal("0.1"), ROUND_HALF_UP))


for what, page in (("states", sys.argv[3]), ("places", sys.argv[2])):
    printed, dash = printed_averages[what], kawasanku(page)
    for source, value in (("housing units", lambda a: report[a.lower()][0]), ("Kawasanku", lambda a: dash[a])):
        off = [a for a, p in printed.items() if one(value(a)) != p]
        gap = max(abs(value(a) - Decimal(p)) for a, p in printed.items())
        print(f"{what}, {source}: equal to the printed average in {len(printed) - len(off)} of {len(printed)}; "
              f"largest gap {gap:.2f}; not equal: {off}")
dash = kawasanku(sys.argv[2])
both = [a for a in dash if a.lower() in report]
print(f"Kawasanku equals the report's average over all living quarters in "
      f"{sum(abs(dash[a] - report[a.lower()][1]) < Decimal('1e-9') for a in both)} of {len(both)} districts; "
      f"not found under the same name: {[a for a in dash if a not in both]}")
```

### All twelve together

In a scratch copy of `scenarios/population/`, outside the repository, Claude Code put the twelve files in `sources/`, pinned their hashes, and named this source in the two settings files as the revised spec asks. `simkit pop check-sources` on that copy gave exit 0, found all eight districts, dropped only `ethnicity`, and used the state tables only for Kuala Lumpur and Putrajaya. That is a rehearsal of task 12, not task 12: nothing in `scenarios/` changes here.

## Extra check: the Klang Valley rows

Not asked for by the ticket. For each district in `scenarios/population/klang-valley.yaml`, it counts the rows in the table, year and spelling those settings name, with the state table where the settings say so. A missing one would print `MISSING`; none did. It leaves out `vehicles` and `household_size`, checked above.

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

- **The ten Parquet tables here:** CC BY 4.0, as each page states.
- **DOSM's site as a whole:** its [Term of Use](https://www.dosm.gov.my/portal-main/article/term-of-use) allows copying, publishing, adapting and commercial use of the data on the portal, if the source is named. It is subject to the [Government Open Data Terms of Use 1.0](https://www.dosm.gov.my/assets/img/article/Terms-of-Use-Government-Open-Data-1-Appendix-B.pdf), which also asks for a link to those terms.
- **The Basic Amenities Survey Report 2024:** its page 2 says the opposite of the site: "All rights reserved", and no reproduction or storage in a database without DOSM's written permission. It also asks anyone who reproduces its content to quote "Source: Department of Statistics Malaysia". **Ahmad's answer, 24 Dec 2026, in chat:** add the car and motorcycle figures, crediting DOSM, without the PDF pages. `ATTRIBUTION.txt` has the credit and the link to the terms.
- **The Special Report: Living Quarters Malaysia:** its page 3 has the same "All rights reserved" notice and asks for the same credit. **Ahmad's answer, 24 Dec 2026, in chat:** he was told it would be handled like the Amenities report, figures only with DOSM credited, and said yes. The CSV has the eight averages. This file also shows the two counts behind each one, 16 numbers from the report, so that they can be checked.
- **The Census 2020 Key Findings:** its PDF says "All rights reserved" too. It was used only to compare. This file repeats one of its averages, Kuala Lumpur's 3.3, and the names of the states that differ.
- **The state labour tables:** the files opened state no terms of their own. **Still open for Ahmad:** do the site's terms cover them? Until he answers, none is committed.

## What is left of #42

- **The search of the annual Labour Force Survey report.** That report was not read.
- **The run in the image.** `docker info`, and `inspect` under `docker run --network none`.

Task 12 can start when the spec revision that answers OQ-15 is merged. Neither check above blocks it.

## 31 Dec 2026: the run in the image, and the search closed

Ahmad's decision of 31 Dec 2026 on ticket #42 (his comment of 05:48 UTC) closes the first point of "What is left of #42" without the report being read. The decision, word for word:

> **Decision: (b), the search is closed with what was found on 24 Dec 2026.**
>
> The four state tables of DOSM's Labour Force Survey time series stand as the result (labour force by age group; employed persons by age group, by occupation and by industry). The annual Labour Force Survey report is not read.

The runs below are entries of `ops/aiops/evidence.sh`, made on the agent host (Linux), with the image built from this worktree at commit `4d87d2ae4f8a02b54b61e8d87a07c25bcf705a4c`. `docker info` is asked for five fields only, which is the choice of this round's brief (Claude Code's): its full output names the host and the Docker daemon, and this repository is public.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-31 09:56:38 UTC · 0 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · 2 lines · SHA-256 `d88b95abf30909387b6aa45e8f7c0cb253231fc27cac1548fdac78ca17e8c5e6`

```
$ git rev-parse HEAD && git status --short --untracked-files=all
4d87d2ae4f8a02b54b61e8d87a07c25bcf705a4c
 M docs/60-evidence/kiro-42.md
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 0** · 2026-12-31 09:56:44 UTC · 0 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · 11 lines · SHA-256 `15d4b596d97424b3cf2f02718e4c63c17e44a4343662f8360b809907f8dd5f06`

```
$ sha256sum kiro-runs/42/inspect.txt kiro-runs/42/sources/population_district.parquet kiro-runs/42/sources/lfs_district.parquet kiro-runs/42/sources/lfs_state_sex.parquet kiro-runs/42/sources/employment_sector.parquet kiro-runs/42/sources/wages_occupation.parquet kiro-runs/42/sources/hh_income_district.parquet kiro-runs/42/sources/hh_income_state.parquet kiro-runs/42/sources/hh_income.parquet kiro-runs/42/sources/hh_poverty_district.parquet kiro-runs/42/sources/hh_poverty_state.parquet
d9b25917b69185ac7286a0d50c0e16000e4fe9e577da0f06dc154196f23d2ceb  kiro-runs/42/inspect.txt
456bca234306c740c523753c62630d409c8713c82cd94b596074a7ca3a024742  kiro-runs/42/sources/population_district.parquet
7a356c0c86280f6c53cfe636834bf23fa780be3b66fa6cc3f7cecfab74c0a895  kiro-runs/42/sources/lfs_district.parquet
86f5d3ae0bc78f070f9f93da19863e7ef3e327393b30916d02a29c4e71baf23d  kiro-runs/42/sources/lfs_state_sex.parquet
854d80b58d53fd20ade20c3823a3671b541378a0f6ec2e63f418e65a0ebf6f10  kiro-runs/42/sources/employment_sector.parquet
f3530e5abe5ed500df0dea377b00bc8a181e515b660d766a453346dca64ced37  kiro-runs/42/sources/wages_occupation.parquet
f43ee8dcf7ae13343483bb19abcdf63e4517126b2b149ea3456670ac75673104  kiro-runs/42/sources/hh_income_district.parquet
606ad545aa8d0f4b4e590bffa28a84a9fc79091b1bbb0f66e1779ec9c1dc7e8f  kiro-runs/42/sources/hh_income_state.parquet
242b10795ba4eeb77f0eb01db447662199886c97d078389cbfb8eae1d05d4c81  kiro-runs/42/sources/hh_income.parquet
9e9269ad507395eb2bb0be58855641b45ca106fb5ae2dab91fc258a598f42e4e  kiro-runs/42/sources/hh_poverty_district.parquet
af3fd822ba0fcecce1a74c990e061ffcff35555605125f3b1e33338fe4e2d9c7  kiro-runs/42/sources/hh_poverty_state.parquet
```
<!-- /evidence E2 -->

<!-- evidence E3 -->
**E3: exit 0** · 2026-12-31 09:56:49 UTC · 0 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · 1 line · SHA-256 `7d0444d8c290f748b2a64f6adc8caa92be5132b58225a4476d5948335576480b`

```
$ docker info --format "server {{.ServerVersion}}, {{.OSType}}/{{.Architecture}}, {{.NCPU}} CPUs, {{.MemTotal}} bytes of memory"
server 29.1.3, linux/x86_64, 48 CPUs, 199388594176 bytes of memory
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 0** · 2026-12-31 09:56:55 UTC · 0 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · image `simkit:dev e9c7720bd7f4` built · 6 lines · SHA-256 `c436ffe6f4de096d3f2540e25894eeae722f401aff552b4ef9cd58a0bff074c1`

```
$ docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev python -c "import sys, pyarrow; print(sys.version.split()[0], pyarrow.__version__)"
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/

sha256:e9c7720bd7f4e6bec559e8f03be991fdfad3d805c07ea3592b8fb18cb66b5dba
3.12.16 26.0.1
```
<!-- /evidence E4 -->

<!-- evidence E5 -->
**E5: exit 0** · 2026-12-31 09:57:11 UTC · 9 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · image `simkit:dev e9c7720bd7f4` · 1 line · SHA-256 `b7ca0935d19d79ff4e1b16da302168eff1e48a5e534cb0ae074e94b9a23ad632`

```
$ mkdir -p /tmp/aiops-42-r1 && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/population_district.parquet --shape population_district > /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/lfs_district.parquet --shape lfs_district >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/lfs_state_sex.parquet --shape lfs_state_sex >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/employment_sector.parquet --shape employment_sector >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/wages_occupation.parquet --shape wages_occupation >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/hh_income_district.parquet --shape hh_income >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/hh_income_state.parquet --shape hh_income >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/hh_income.parquet --shape hh_income >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/hh_poverty_district.parquet --shape hh_poverty >> /tmp/aiops-42-r1/inspect-image.txt && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop inspect --file kiro-runs/42/sources/hh_poverty_state.parquet --shape hh_poverty >> /tmp/aiops-42-r1/inspect-image.txt && wc -l -c /tmp/aiops-42-r1/inspect-image.txt
   10 12447 /tmp/aiops-42-r1/inspect-image.txt
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 0** · 2026-12-31 09:57:25 UTC · 0 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · 2 lines · SHA-256 `498e782b5cef92afecbab15b27d09ec6e817cf550fc022f0f8aea33ee4ba393f`

```
$ diff kiro-runs/42/inspect.txt /tmp/aiops-42-r1/inspect-image.txt && sha256sum kiro-runs/42/inspect.txt /tmp/aiops-42-r1/inspect-image.txt
d9b25917b69185ac7286a0d50c0e16000e4fe9e577da0f06dc154196f23d2ceb  kiro-runs/42/inspect.txt
d9b25917b69185ac7286a0d50c0e16000e4fe9e577da0f06dc154196f23d2ceb  /tmp/aiops-42-r1/inspect-image.txt
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 0** · 2026-12-31 09:57:30 UTC · 0 s · commit `4d87d2ae4f8a` · code `65850b2acfb7` · 1 line · SHA-256 `3d676bed3447200c520f73575ed56c2ed83a7c33227eef8ee90a80e9d409ff4d`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/kiro-42.md
```
<!-- /evidence E7 -->

**Result.**
The image's output equals `kiro-runs/42/inspect.txt` byte for byte: E6 shows no line from `diff` and the same SHA-256 for both files. The image has Python 3.12.16 and pyarrow 26.0.1 (E4); the laptop's run (line 66) had Python 3.12.10 and pyarrow 26.0.1. The second point of "What is left of #42", the run in the image, is thereby done.
