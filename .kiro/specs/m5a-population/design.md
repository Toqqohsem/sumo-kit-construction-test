# M5a Population generator: design

Stage 40 (plan, part 1). This design implements the requirements (R…), decisions (D1–D23) and open questions (OQ-1–OQ-20) in `requirements.md`. Table and column facts come from requirements › Source facts, checked on 7 Dec 2026. The Kiro source task (task 11) confirms them on the files themselves, and the build stops on any difference (R1.4). §1 to §14 are the population build. §15 is the cross-check of R7 (D16–D23), which is no part of the build.

Revised on 10 Dec 2026 (ticket #41), after tasks 1–10 were built (PR #26). The completion report (`docs/50-implementations/m5a-population.md`, "Proposed spec or rule changes") lists three changes for a later revision of this design. This revision makes them and records one answer:
- **§5 item 3 and §7 catch up with the code** (completion report, deviations 3 and 5–7): the forbidden tokens the build added, and the gate rules it added, each with its exit code. §5 item 3 now also words the token split as the code does it, which no deviation records: on any whitespace where this design first said spaces, and, where it said case changes, only before a capital letter that follows a lower-case letter or a digit, so `HHName` and `RACEcode` are not split and pass. §13 and §14 follow §7, and R3.2 is reworded to agree with it. No code changes for these.
- **§9 changes the design:** `code_sha256` covers four more files. The code does not do this yet. Task 15 builds it, and task 13 waits for task 15.
- **OQ-17 is answered** (Ahmad, 9 Dec 2026, ticket #42). `requirements.md` and task 12 record the answer.

This revision covers only the passages named above, and the three notes at the top of `tasks.md` that task 15 needs (the order, the start condition, the fourth delivery). Deviations 2, 4, 8, 9, 11, 13, 15 and 16 of the completion report also leave text that differs from the code: 2 in this design's first paragraph and in §5 item 2, 4 in §7, 8 in §6, 9 in §5 item 6, 11 in §11, 13 in §6 and §10, 15 in §9, and 16 in §7 (the template's bins). The report does not put them on its revision list, and this revision does not decide them.

Revised on 24 Dec 2026 (ticket #42), after task 11's sources were fetched:
- **OQ-15 is answered:** household size comes from DOSM's *Special Report: Living Quarters Malaysia*, Table 3 (Census 2020). The source id `census2020_kf_district` becomes `living_quarters_2020_t3` in §3 and §4. Its average is worked out from two printed counts, which §4 now allows for this one measure. In `requirements.md`, § Source facts, R5.2, D3, D8, OQ-1, OQ-3, OQ-15 and M5a-P2 follow.
- **Transcriptions commit figures, not report pages** (Ahmad, 24 Dec 2026): §4, D3 and task 11.
- **One correction:** the Excel file of the Amenities report has the table on sheet `3.8`, not "Table 3" (§4).
- **`published_mean` becomes `source_mean`** in the `household_size` check of `checks.json` (§11), because this average is worked out and not published. The income check keeps its `published_mean`.
- **Not built yet:** task 12 makes the matching changes to the settings, one test, the check's key and the lineage text.

Revised on 31 Dec 2026 (ticket #66), after two refusals of the gate were built and merged (ticket #97, pull request #103, 30 Dec 2026). Ahmad decided both on ticket #66 on 28 Dec 2026. His decision ends: "2 and 4 need a fix ticket, and design §7 gains both rules."
- **Point 2, in his words:** "YAML's own value forms: **(b), refuse each with a gate reason that says "quote it"**: the unquoted date, the unquoted trip counts and the unquoted times."
- **Point 4, in his words:** "A row whose `key` holds a value that names nothing: **(b), refuse it with a gate reason.**"
- **§7 gains both rules,** as the code has them, in a list of their own: "Rules decided on ticket #66", with each reason's words. The list marks as the build's reading (ticket #97) what the decision's words do not settle. After the list, "Not covered by these two rules" names three cases that the two rules do not cover.
- **Other passages follow the two rules.** In §7, the first rule of "The gate" and the list of values whose type the gate leaves unchecked point to the new list, and "Three outcomes" speaks of three lists of rules. In §14, a bullet names the new tests.
- **Nothing else changes.** No code changes with this revision. `requirements.md` and `tasks.md` hold no sentence that the two rules made untrue. Points 1 and 3 of the decision are "leave it". These proposals in the completion report are not made here: the words "in quotes" that ticket #97's section proposes for two comments of §7's schema, which the two rules did not make less complete (the revision for ticket #76, below, has since added them); the changes that other tickets' sections propose for this design; and the change that ticket #51's section proposes for `tasks.md` (task 9's list of cases).

Revised on 31 Dec 2026 (ticket #76). Ahmad decided both things this revision rests on. On 24 Dec 2026 he chose to use the public dataset Nemotron-Personas-Malaysia as a cross-check only (ticket #76). On 31 Dec 2026 he closed the search for DOSM's own labour tables (ticket #42). Nothing is built yet: no code, test, setting or source changes with this revision, and nothing changes in how the population is generated.
- **Part 1, the record of the search.**
  - In `requirements.md`: § Source facts gains a row for the four state tables found on 24 Dec 2026, and its `employment_sector` and `wages_occupation` rows point to it. OQ-20 asks whether M5a uses any of the four. R5.3, D10, D15 and OQ-18 are corrected where the tables, or the end of the search, made a sentence untrue or incomplete.
  - In `tasks.md`: task 11's report line names occupation by state, and records how the search ended.
  - No passage of §1 to §14 changes for part 1.
- **Part 2, the cross-check.** It is specified and not built:
  - in `requirements.md`: R7.1 to R7.10, D16 to D23 and M5a-P6;
  - here: §15, three lines in §2 and two rows in §14;
  - in `tasks.md`: tasks 16 to 19, and the conventions at its top follow.
- **Small remarks from ticket #66's two reviews are settled with it,** each in a file this revision changes anyway. None changes a rule:
  - in the paragraph above: where the three uncovered cases stand, and the list of proposals not made, which read as a full count of two;
  - in §7's schema: the words "in quotes" are added to the comments on `approval` and `day_start`, as ticket #97's section of the completion report proposes. They say what the rule "Quote it" already asks. The template `scenarios/population/trip-model.yaml` is not changed with this revision;
  - in §7, "Rules decided on ticket #66" and "Not covered by these two rules": a reason for each trip count is marked as the build's reading; a start that is text but no time keeps its reason only with a usable `day_start`; the checks that end are those of the bin's times; the placeholder for an integer too long to print; which two rules "both rules" names; the capital letter of a quotation; and that the three uncovered cases are Ahmad's to decide;
  - in §14: the three cases that were "known from the code only" have had tests since ticket #65;
  - in `requirements.md`: R3.2 points to §7 for the gate's rules, and OQ-9 quotes the reasons the build gives.

## 1. Overview

```
simkit pop inspect --file FILE --shape SHAPE
    no hashes needed: print a table's columns, years, and the district and state names it uses (for the Kiro task)
simkit pop check-sources --settings FILE
    hash every source the settings use against the sources file; read each table; print what each provides
simkit pop build --settings FILE --version NAME --out STORE [--trip-model FILE] [--work DIR]
  1. inputs     settings -> sources file and polygons file; verify hashes (R1.2); import tables (R1.3-R1.6)
  2. persons    per district, sex and age band: the published count x 1,000 x fraction (D2)
  3. households group persons (D8); income (R2.3); vehicles (D11); home places (OQ-7)
  4. people     labour status (D9); sector and occupation (D10); driving style (R2.6); route familiarity null (R2.8)
  5. trips      only when the trip model passes the gate (R3; D5)
  6. checks     match test, comparisons, feasibility and diversity, bias tests (R5) -> checks.json
  7. bundle     inputs/population/<region>/<version>/ (R4)
sim/tools/upload_population.sh <stage> <store> <region> <version> <manifest-sha256>     Ahmad only (R4.5)
```

- **Inputs from the settings.** The settings file names the sources file and the polygons file by paths relative to itself, and pins the polygons file by SHA-256 and network version. With the sources file's hashes, one settings file pins everything a build reads, apart from the trip model.
- **Writing.** Steps 1–6 write only to the work folder. `--work` defaults to a temporary folder whose path the build prints, kept on failure. Step 7 runs only when every check that can fail passed (R5.5), and never overwrites a version (R4.3).
- **Version names.** `--version` must have D13's form, `<region_code>-<4-digit year>-v<N>` with N from 1 and no leading zero, and the year must equal `data_year`; otherwise exit 2.
- **One district at a time.** Each district is generated and written in turn, in ascending district-code order (§10).
- **No AWS.** `STORE` is a local folder laid out like the bucket, and a URL is refused (R6.1). Ahmad uploads (§9).
- **Polygons.** They come from `scenarios/regions/klang-valley.geojson` (M3 revision, task 14), or the synthetic region's file in tests (D7). The file is a FeatureCollection, one Feature per district, with a `district` property and MultiPolygon geometry.

## 2. Files

```
sim/simkit/pop/
  __init__.py
  cli.py            `simkit pop inspect | check-sources | build`; registered in sim/simkit/cli.py
  config.py         pydantic models: Settings, Sources, TripModel; the trip-model gate
  sources.py        hash check; readers per table shape; forbidden columns; name map; state substitutions
  polygons.py       load the polygons file; check its districts equal the settings'; point-in-polygon with a band index
  persons.py        D2
  households.py     D8; income; vehicles (D11); homes (OQ-7)
  labour.py         D9 (iterative proportional fitting), D10
  style.py          R2.6
  trips.py          R3 (gated)
  lineage.py        column lineage: Parquet field metadata and lineage.json
  checks.py         R5
  rowhash.py        M2's row-hash definition, streamed in batches over the rows in file order
  bundle.py         R4: Parquet writing, manifest, refusal of an existing version
  ids.py            R2.9
sim/simkit/cli.py                  + `simkit pop`
sim/simkit/errors.py               + PopulationChecksFailed (exit 9; D12)
sim/simkit/schema_export.py        + population-settings, population-sources, trip-model schemas
sim/tools/upload_population.sh     Ahmad only (R4.5)
sim/tools/pop_crosscheck.py        the cross-check of R7 (§15; D16): not part of the simkit package; not built yet (task 16)
sim/tools/pop_crosscheck.yaml      its settings: the dataset's identity and pins, and the name maps, empty until task 18
scenarios/population/
  .gitattributes                   LF for the settings, sources file and trip model; `sources/**` untouched (`-text`), so raw files
                                   keep their published bytes; Parquet, PDF and Excel binary
  klang-valley.yaml                the Klang Valley settings (§3)
  sources.yaml                     every source (§4); hashes filled by task 12 from Kiro's run
  sources/                         the fetched and transcribed files (D3); empty until task 12
  trip-model.yaml                  the template: every value TODO(calibration), approval null (§7)
scenarios/schema/population-settings.schema.json, population-sources.schema.json, trip-model.schema.json
sim/tests/unit/pop/                host tests, every file named test_pop_*.py (M2 has test_config.py); any helper module has a
                                   unique basename too (no __init__.py); a test that reads scenarios/ skips when it is absent
                                   (the image collects sim/tests but has no scenarios/), as test_schema_export does
sim/tests/unit/pop/test_pop_crosscheck.py   the cross-check's host tests (§15; task 16); they skip where sim/tools is absent
sim/tests/fixtures/pop/            the synthetic region (D7); README
docs/50-implementations/m5a-population.md, docs/60-evidence/m5a-population.md
```

Everything in `sim/tests/fixtures/pop/` is invented and says so in its README and in a `note` field or header in every file: district names, counts, incomes, shares, polygons, and the trip model. None of it is a real place or a real figure.

## 3. Settings (`scenarios/population/klang-valley.yaml`)

```yaml
region: klang-valley
region_code: klv                     # D13: versions are klv-<year>-v<N>
sources: sources.yaml                # relative to this file
polygons:                            # M3 task 14 commits the file; its hash and network are filled when it lands
  file: ../regions/klang-valley.geojson
  sha256: null                       # build refuses null (exit 2); check-sources does not read the polygons
  network: klang-valley/v1
data_year: 2024                      # OQ-1
seed: 1                              # every draw derives from it (R4.4)
sample_fraction: "1.0"               # OQ-2; a string, read as Decimal
districts:                           # region districts -> each table's spelling (R1.5). Codes sort the output (§10)
  - {name: "Gombak", code: gom, state: Selangor, names: {default: "Gombak"}}
  - {name: "Hulu Langat", code: hlg, state: Selangor,
     names: {default: "Ulu Langat", "lfs_district@2018-2020": "Hulu Langat"}}
  - {name: "Klang", code: klg, state: Selangor, names: {default: "Klang"}}
  - {name: "Kuala Langat", code: klt, state: Selangor, names: {default: "Kuala Langat"}}
  - {name: "Kuala Lumpur", code: kul, state: "W.P. Kuala Lumpur",
     names: {default: "W.P. Kuala Lumpur", amenities_2024_t3_8: "Kuala Lumpur",
             living_quarters_2020_t3: "W.P. KUALA LUMPUR"},
     state_tables: [labour, income, poverty]}                      # D4
  - {name: "Petaling", code: pet, state: Selangor, names: {default: "Petaling"}}
  - {name: "Putrajaya", code: pjy, state: "W.P. Putrajaya",
     names: {default: "W.P. Putrajaya", amenities_2024_t3_8: "Putrajaya",
             living_quarters_2020_t3: "W.P. PUTRAJAYA"},
     state_tables: [labour, income, poverty]}
  - {name: "Sepang", code: sep, state: Selangor, names: {default: "Sepang"}}
attributes:                          # which source feeds which attribute, for which year
  persons:        {source: population_district, year: 2024}
  labour:         {source: lfs_district, year: 2024, state_source: lfs_state_sex}    # D9 also reads the state's sex split
  sector:         {source: employment_sector, year: 2024}                          # OQ-18
  occupation:     {source: wages_occupation, year: 2024}
  income:         {source: hh_income_district, year: 2024, state_source: hh_income_state}
  poverty:        {source: hh_poverty_district, year: 2024, state_source: hh_poverty_state}
  national_income: {source: hh_income, year: 2024}                                 # the national median, for relative poverty
  vehicles:       {source: amenities_2024_t3_8, year: 2024}
  household_size: {source: living_quarters_2020_t3, year: 2020}                    # OQ-15
methods:
  household_size: zero_truncated_poisson         # D8, OQ-3
  head_min_age_band: "20-24"                     # D8, OQ-3
  home_place: uniform_in_district                # OQ-7
income_bands: null                               # OQ-4
poverty_line: null                               # OQ-4: absolute poverty line income per state, with its source
driving_style_shares: null                       # OQ-6: {source: <sources id>, shares: {style: share}}
checks:
  match_cell_tolerance: 0                        # OQ-8
  bias_fail_threshold: null                      # OQ-13: report only
```

- **Codes.** `code` is a three-letter id prefix per district (R2.9): unique and lowercase.
- **Name keys.** A table's spelling of a district is found in order:
  1. `<source id>@<from year>-<to year>`, when the year falls in the range;
  2. `<source id>`;
  3. `default`.

  No other key form is valid, and the model rejects an unknown source id.
- **Polygons.** The build hashes the polygons file against `polygons.sha256`, and stops on a mismatch or a null hash (exit 2). The file must hold exactly the settings' districts, matched on its `district` property, or the build stops (exit 2). Its top-level `extract_sha256` is copied into the manifest and the lineage.
- **State tables.** `state_tables` lists the attributes a district takes from that attribute's `state_source`, reading the row named `state` (D4).

## 4. Sources (`scenarios/population/sources.yaml`)

Each entry: `id`, `url` (the file downloaded, or for a transcription the document), `file` (relative path), `sha256` (null in the template; `build` and `check-sources` refuse a null hash with exit 2), `licence`, `publisher`, `shape` (§5), and, for a transcription, `transcribed: {document, document_sha256, table, pages, by, checked_by}`: the hash of the published file the values were read from proves which edition was used. The template lists every source the Klang Valley settings name, with these URLs:

| id | URL | Shape |
| --- | --- | --- |
| `population_district` | https://storage.dosm.gov.my/population/population_district.parquet | `population_district` |
| `lfs_district` | https://storage.dosm.gov.my/labour/lfs_district.parquet | `lfs_district` |
| `lfs_state_sex` | the Parquet link on https://open.dosm.gov.my/data-catalogue/lfs_state_sex | `lfs_state_sex` |
| `employment_sector` | https://storage.dosm.gov.my/labour/employment_sector.parquet | `employment_sector` |
| `wages_occupation` | https://storage.dosm.gov.my/labour/wages_occupation.parquet | `wages_occupation` |
| `hh_income_district` | https://storage.dosm.gov.my/hies/hh_income_district.parquet | `hh_income` (district) |
| `hh_income_state` | the Parquet link on https://open.dosm.gov.my/data-catalogue/hh_income_state | `hh_income` (state) |
| `hh_income` | the Parquet link on https://open.dosm.gov.my/data-catalogue/hh_income | `hh_income` (national) |
| `hh_poverty_district` | https://storage.dosm.gov.my/hies/hh_poverty_district.parquet | `hh_poverty` (district) |
| `hh_poverty_state` | the Parquet link on https://open.dosm.gov.my/data-catalogue/hh_poverty_state | `hh_poverty` (state) |
| `amenities_2024_t3_8` | the report's district table in Excel, https://www.dosm.gov.my/uploads/release-content/file_20260330112356.xlsx (sheet `3.8`), checked against the PDF, https://www.dosm.gov.my/uploads/release-content/file_20260330113350.pdf (Table 3.8, pp. 86, 88) | `transcribed` |
| `living_quarters_2020_t3` | https://www.dosm.gov.my/uploads/release-content/file_20260423103829.pdf (*Special Report: Living Quarters Malaysia*, Table 3, "Housing unit" rows, 2020: PDF pp. 239–242, 283, 284, printed 223–226, 267, 268) | `transcribed` |

"The Parquet link on <page>" is the page's own download link. Kiro copies it from the page and reports it; it does not choose a source.

**Transcribed tables** are CSV with the header `district,measure,value,unit`:

| Source | `measure` | `unit` |
| --- | --- | --- |
| `amenities_2024_t3_8` | `households_owning_car` | `percent_of_households` |
| `amenities_2024_t3_8` | `households_owning_motorcycle` | `percent_of_households` |
| `living_quarters_2020_t3` | `average_household_size` | `persons` |

- Values are written as printed, with the same decimals. The one exception is `average_household_size`, which the report does not print: it is population ÷ households of the district's "Housing unit" row for 2020, rounded half up to four decimals. Task 11's evidence must show both counts for each district.
- `district` is spelled as printed; the settings' name map maps it.
- The provenance lives in `sources.yaml`, not in the CSV.
- The reports' pages are not committed. The evidence gives each report's SHA-256 and the page numbers read.

**Licence.** Every source must carry a licence. The bundle's `ATTRIBUTION.txt` lists each source with its publisher, URL and licence, and the polygons with "© OpenStreetMap contributors; ODbL 1.0" and the network version they came from. If a report states no reuse licence, task 11 reports it and task 12 asks Ahmad before the file is used. Both transcribed reports say "All rights reserved", while DOSM's site terms allow reuse of its data with the source named. Ahmad was told of both and chose, on 24 Dec 2026, to commit the figures only, with DOSM credited.

## 5. Import (R1)

1. **Hashes.** Hash every file of every source the settings use. A mismatch or a null pinned hash stops the build (exit 2), naming the file and both hashes (R1.2). A missing file stops it with exit 3.
2. **Reading.** Each file is read by its shape's reader. Parquet goes through pyarrow; CSV through the standard `csv` module. Every value is parsed explicitly: integers, `Decimal` for published figures, never float guessing. A reader declares its columns and their types, and stops on any difference (R1.4). The `hh_income` reader accepts the state table's integer mean and float median.
3. **Forbidden columns (R1.3).**
   - Where an `ethnicity` column exists, the reader keeps only `overall` rows, then drops the column.
   - Then every remaining column name is split into tokens on `_`, `-` and whitespace, and before a capital letter (`A` to `Z`) that follows a lower-case letter (`a` to `z`) or a digit. A column is dropped if any token is in {`ethnic`, `ethnicity`, `race`, `races`, `racial`, `religion`, `religious`, `name`, `names`, `surname`, `surnames`, `fullname`, `firstname`, `lastname`, `forename`, `forenames`, `bangsa`, `kaum`, `etnik`, `agama`, `nama`}, or starts with `ethnic` or `religio`. The split sees no other boundary: by the code, `HHName` and `RACEcode` are one token each, and pass.
   - **Added by the build** (completion report, deviation 3): `races`, `racial`, `surname`, `surnames`, `fullname`, `firstname`, `lastname`, `forename` and `forenames`. R1.3 asks for every column "whose name is about ethnicity, race, religion or a person's name", and the token split cannot see plurals and compounds. None of `races_total`, `racial_group`, `Surname` and `lastname_initial` holds one of the twelve tokens this design first listed; a test (`test_forbidden_tokens`) shows that each is forbidden now.
   - No column is exempt from the check. Tokens, not substrings, keep look-alikes from matching. A test (`test_forbidden_tokens`) shows that `trace`, `rename_flag` and `embraces` pass, and the planted-column test keeps `trace_id`. `rename` on its own has no test: by the code it passes, because its one token is not a forbidden token and starts with neither prefix.
   - Dropped columns are listed in the report. The same check runs again on every table the bundle writes (R5.4).
4. **Names (R1.5).** Resolve as in §3. A district missing from a table it needs stops the build, unless that attribute is in the district's `state_tables` (R1.4, R1.6).
5. **Years.** A table must have the year the settings ask for. There is no nearest-year fallback.
6. **Percent tables.**
   - `employment_sector` and the transcribed percent tables are in percent.
   - A set of shares must sum to 100 within its rounding bound: half a unit in the last printed decimal, times the number of shares. For example, 0.15 for three shares printed to one decimal.
   - Shares are then normalised to sum to exactly 1; outside the bound the build stops.
   - The trip model's own shares use the tight 1e-9 tolerance instead (§7).

## 6. Generation (R2)

**Randomness.**
- Every draw comes from `simkit.rng.for_purpose(seed, purpose)`, one purpose per step and district: `persons:<code>`, `hhsize:<code>`, `heads:<code>`, `fill:<code>`, `income:<code>`, `car:<code>`, `moto:<code>`, `home:<code>`, `labour:<code>`, `sector:<code>`, `job:<code>`, `style:<code>`; for trips, `trips:<code>`, `purpose:<code>`, `depart:<code>`, `mode:<code>` and `dest:<code>`. Each district's own draws therefore do not depend on any other district's. (A destination rule that spans the region still reads other districts' places.)
- Categories are always drawn in sorted order, never in the order a YAML or table lists them. Sets are sorted before iteration. Nothing uses `hash()`.

**Data in memory.** Columns are held as Python lists, or `array` arrays of integer category codes, one per column, never per-row dicts.

**The steps:**
- **Persons (D2).** For each sex in (`female`, `male`) and each age band from `0-4` to `85+`, the count is `round_half_up(Decimal(repr(v)) × 1000 × Decimal(fraction))`.
  - The reader asserts that `v` has at most one decimal.
  - Persons are created in sex and band order, then shuffled with `persons:<code>`.
  - The published district total is the row `sex=both, age=overall, ethnicity=overall`.
- **Households (D8).**
  1. Solve λ for the zero-truncated Poisson whose mean λ / (1 − e^−λ) equals the district's average size m (OQ-15), by bisection in (0, m) to 1e-12. The build stops if m ≤ 1.
  2. Draw sizes by inversion of the zero-truncated Poisson distribution (`hhsize:<code>`), until they reach the district's persons; the last household takes the remainder.
  3. Seed each household with one person from the band `head_min_age_band` or older (`heads:<code>`).
  4. Fill the remaining places from the remaining persons, shuffled (`fill:<code>`).

  If the district has fewer eligible heads than households, the build stops (exit 2): the assumption does not fit that district.
- **Income (R2.3).** Fit μ = ln(median) and σ = √(2 ln(mean / median)). If the mean is not above the median, no log-normal fits, and the build stops (exit 2). Draws use `income:<code>`, rounded to whole ringgit. The value is independent of the household (D15).
- **Vehicles (D11).**
  - Exactly `round_half_up(share × households)` households get `owns_car = true`. They are chosen by `car:<code>` from the households sorted by id.
  - Motorcycles are chosen the same way, independently, by `moto:<code>` (D15).
- **Home places (OQ-7, option a).**
  - Draw uniformly in the district's bounding box, round to 1e-6 degrees, and keep the first rounded point inside its MultiPolygon (`home:<code>`). Inside means inside an outer ring and outside that polygon's inner rings (holes).
  - Point-in-polygon uses a band index: edges are bucketed by latitude band once per district, so a test touches only one band's edges. This matters for OSM boundaries with thousands of vertices.
  - The evidence records each district's vertex count, tries per home, and time.
  - OSM boundaries that run offshore can put homes in the sea (OQ-7).
- **Labour (D9).**
  1. For each district, build a 2 × 3 table (sex × employed, unemployed, outside). Seed it with the state's published sex × status counts from `lfs_state_sex`.
  2. Fit it by iterative proportional fitting to two margins: the generated persons aged 15–64 by sex, and the district's status shares (from `lfs_district`, or for a federal territory the state's both-sexes row in `lfs_state_sex`, or the sum of its male and female rows if it has none) times the generated 15–64 total. The fit keeps the state's sex × status odds ratios. It stops when no cell changes by more than 1e-9 persons between rounds, or after 1,000 rounds (then exit 2).
  3. Round each sex's row to whole persons by largest remainder. Ties break in the fixed category order (employed, unemployed, outside).
  4. Assign statuses at random within each sex (`labour:<code>`). Everyone else is `not_working_age`.
- **Sector and occupation (D10).** For each employed person, `sector` is drawn from the sector shares for their sex (`sector:<code>`). `job` is drawn from the `wages_occupation` recipients for their sex, without `overall` (`job:<code>`).
- **Driving style (R2.6).**
  - When `driving_style_shares` is set, a person's style is drawn in person-id order from `style:<code>`.
  - `style.draw(shares, rng)` receives no person attribute. The test inspects its signature and its single call site.
  - When the setting is null, the column is null.

### Tables

| Table | Column | Type | Notes |
| --- | --- | --- | --- |
| households | `household_id` | string | `<code>h<7 digits>` |
| | `district` | string | the settings' district name |
| | `size` | int32 | persons |
| | `income_rm_per_month` | int32 | ringgit, gross, nominal |
| | `income_band` | string, nullable | OQ-4 |
| | `below_poverty_line` | bool, nullable | OQ-4 |
| | `owns_car`, `owns_motorcycle` | bool | D11 |
| | `home_lon`, `home_lat` | float64 | WGS84 degrees |
| persons | `person_id` | string | `<code>p<7 digits>` |
| | `household_id`, `district` | string | |
| | `sex` | string | female, male |
| | `age_band` | string | `0-4` … `85+` |
| | `labour_status` | string | employed, unemployed, outside, not_working_age |
| | `sector`, `job` | string, nullable | employed only; `job` is the MASCO major group |
| | `driving_style` | string, nullable | OQ-6 |
| | `route_familiarity` | string, nullable | OQ-16 |
| trips | `trip_id` | string | `<person_id>-<trip_no>`, the SUMO vehicle id |
| | `person_id`, `trip_no` | string, int32 | `trip_no` from 1, in departure order |
| | `purpose`, `mode` | string | from the trip model |
| | `origin_lon`, `origin_lat`, `origin_district` | float64, float64, string | D6 |
| | `destination_lon`, `destination_lat`, `destination_district` | float64, float64, string | D6 |
| | `depart_time` | float64 | whole seconds since 00:00 MYT on the population's day (§7) |
| | `vehicle_class` | string, nullable | passenger, motorcycle; null for a trip with no road vehicle |

**Row order.** Rows go districts first, in ascending code order. Within a district, households and persons go by id, and trips by (`person_id`, `trip_no`). That file order is the order the row hash uses (§9). `trip_no` is numeric, so trip 10 never sorts before trip 2.

## 7. The trip model and its gate (R3; D5)

`scenarios/population/trip-model.yaml` holds the structure, with every value `TODO(calibration)` and `approval` empty. The schema below is a first draft for a model nobody has written yet; if your answers to OQ-9–OQ-11 need another shape, that is a spec change before task 6.

```yaml
approval: {by: null, date: null}           # your name and the date you approved this version, the date in quotes
day_start: TODO(calibration)               # HH:MM, in quotes; times before it belong to the next morning (OQ-10)
sources:                                   # every citation a block may name
  - {id: <short id>, citation: "<author, year, title>", url: <url>, where: "<table or page>"}
who_travels: {rule: TODO(calibration), source: TODO(calibration)}   # every_person | employed_only | by_age_band
trips_per_day:                             # rows keyed by any of: age_band, labour_status, sex
  - {key: {labour_status: employed}, distribution: {"0": TODO(calibration), "2": TODO(calibration)},
     source: TODO(calibration)}
purposes:
  - {key: {labour_status: employed}, shares: {work: TODO(calibration), leisure: TODO(calibration)},
     source: TODO(calibration)}
return_home: TODO(calibration)             # true: each person's last trip goes home
modes:                                     # by household ownership; a mode maps to a vehicle class or none
  - {key: {owns_car: true, owns_motorcycle: false},
     shares: {car_driver: TODO(calibration), no_vehicle: TODO(calibration)}, source: TODO(calibration)}
mode_vehicle: {car_driver: passenger, motorcycle_rider: motorcycle, no_vehicle: null}
depart_profiles:                           # per purpose: bins of (from HH:MM, to HH:MM, share)
  - {purpose: work, bins: [["06:30", "07:00", TODO(calibration)]], source: TODO(calibration)}
destination: {rule: TODO(calibration), parameters: {}, source: TODO(calibration)}
             # same_district | uniform_in_region (no parameters) | gravity (parameters: named numbers)
```

**The gate.** It returns every reason it fails, not just the first:
- `approval.by` and `approval.date` are set, and `day_start` is a valid `HH:MM`. An `approval.date` that YAML loaded as a date, and a `day_start` that it loaded as a whole number, get the reasons of "Quote it" (rules decided on ticket #66, below).
- No `TODO(calibration)` remains anywhere.
- Every numeric leaf is a number, and every set of shares sums to 1 within 1e-9.
- Every block's `source` is either the id of an entry in `sources` (with a non-empty `citation`, `url` and `where`) or the word `assumption`.
- A block that reads age, sex, labour status, sector, job or income must name a `sources` id; `assumption` is not enough there (R3.4, OQ-19). That covers a block keyed on any of them, the `who_travels` rules `employed_only` and `by_age_band`, and any destination parameter that weights by employment or income.
- `who_travels.rule` and `destination.rule` are among the listed rules.
- Every departure bin ends after it starts, once both ends are mapped by `day_start`; a bin that would straddle `day_start` is refused (split it into two). The two ends are mapped differently (completion report, deviation 7):
  - a bin's start before `day_start` maps to the next morning, t + 86,400;
  - a bin's end at or before `day_start` maps to the next morning too. So a bin may end exactly at `day_start`: with `day_start` 04:00, the bin `["00:00", "04:00"]` closes the day. With one rule for both ends, as this design first had it, that bin was refused as straddling.
- `gravity` parameters are named numbers with a source.
- `approval.by` is not `synthetic fixture` unless the environment variable `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL=1` is set. The tests set it, and nothing else does.

**Rules the build added** (completion report, deviation 5). Each closes a way an approved model could be read differently from what its author meant:
- **One row for every traveller.** Every person whom `who_travels` selects matches exactly one row of `trips_per_day`, one of `purposes` and one of `modes`. A row matches when every field of its `key` equals the person's value, so an empty key matches everyone. The gate checks each of the three blocks against every combination of age band, labour status (`not_working_age` included), sex, `owns_car` and `owns_motorcycle`, whether or not a generated person can have that combination:
  - two rows that match one combination are refused, for any combination (an overlap);
  - a combination that `who_travels` selects and that no row matches is refused (a gap: that person would have nothing to draw from). A combination that `who_travels` does not select may go without a row. Gaps are looked for only when `who_travels.rule` is one of the listed rules.

  For each block the gate names the first combination that fails, not every one.
- **One depart profile per purpose.** A second profile for the same purpose is refused: it would silently replace the first.
- **Nothing that would be ignored.**
  - `destination.parameters` must be empty under `same_district` and `uniform_in_region`, which take none.
  - `who_travels.age_bands` is the list of age bands that the rule `by_age_band` selects (the schema above does not show it). Under any other rule, a list that is not empty is refused.
- **A bin needs a width.** A bin whose start and end are the same time is refused, at any time of day. At `day_start` it would otherwise read as a whole day.
- **A mistyped block is a reason, not a crash:** a list or a number where a mapping or a list belongs, for example `who_travels` written as a list, or `trips_per_day` as a number. A trip model that is not a mapping at all gives one reason. There are two exceptions, where the gate gives no reason:
  - null, or an empty value of the wrong type (`[]` for a mapping, `{}` for a list, `0`, `""`, `false`), in `sources`, a row's `key`, `who_travels.age_bands` (unless the rule is `by_age_band`) and `destination.parameters`. The gate reads such a value as the field's empty default, which is allowed there;
  - a mistyped `destination.parameters`, empty or not, when `destination.rule` is not `same_district` or `uniform_in_region`. The gate reads the parameters only under those two rules.

  When the model has no other reason against it, the typed model refuses the value and the build stops (exit 2): the third case of "An invalid model" below. When it has one, the typed model is not run, and no reason says that the value is mistyped: the model fails the gate (exit 0), or, if it holds an unknown key, the build stops (exit 2). A `mode_vehicle` or `depart_profiles` that is null, or empty and of the wrong type, is read as empty too, but there a reason follows for each mode left without an entry and each purpose left without a profile.

  Where text belongs, the gate leaves the type of some values unchecked. In the fields below, a number, `true` or `false`, a date, a list or a mapping gets no reason for its type, with the same two outcomes as above:
  - a top-level `note`, whether the value is empty or not;
  - `approval.by`, when the value is not empty, and `approval.date`, when the value is not empty and not a date: a date there gets the reason of "Quote it" (rules decided on ticket #66, below);
  - a `sources` entry's `citation`, `url` and `where`, when the value is not empty.

  This list is not complete: this design does not list every value or key whose type the gate leaves unchecked.

**Rules decided on ticket #66** (Ahmad, 28 Dec 2026: points 2 and 4 of his decision, quoted at the head of this file; built by ticket #97). Each refusal is a gate reason, so the model fails the gate ("Three outcomes" below): no trips, and exit 0 unless something else stops the build.
- **Quote it** (point 2). A date, a trip count and a time are text in a trip model, so each is written in quotes. Unquoted, YAML can load one as a type of its own: a date as a date, and a trip count or a time as a whole number. The gate looks for that in four places, and gives a reason that says to quote the value:
  - **`approval.date` that loaded as a date.** For `date: 2026-12-20` the reason is `approval.date: 2026-12-20 is a date to YAML, not text; quote it ("2026-12-20")`. The date varies, and is shown twice. The reason is given beside the reason of any other rule that fails, not in place of one.
  - **A key of a `distribution` in `trips_per_day` that loaded as a whole number.** Each such key gets a reason of its own, which is the build's reading (the points below). For the key `0` of the first row it is `trips_per_day[0].distribution: the trip count 0 is a number to YAML, not text; quote it ("0")`. The row's index, counted from 0, and the count, shown twice, vary.
  - **`day_start` that loaded as a whole number.** For `day_start: 10:00`, which loads as 600, the reason is `day_start: 600 is a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote the time, as in "18:00"`. The number varies.
  - **A bin of `depart_profiles` whose start or end loaded as a whole number.** For `[18:00, 23:59, 0.5]`, which loads as `[1080, 1439, 0.5]`, as the first bin of the second profile, the reason is `depart_profiles[1].bins[0]: [1080, 1439] holds a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote each time, as in "18:00"`. The two indexes, counted from 0, and the bin's start and end as loaded vary. An end that is text is shown in single quotes, as in `[1080, '23:59']`.

  The words "YAML reads an unquoted time such as 18:00 as a number" are part of both time reasons. What the repository shows of them: the rule's tests assert that the loader gives 1080 for `18:00`, 1439 for `23:59` and 600 for `10:00`. Which unquoted times load as numbers was measured once, in a scratch probe that is not an evidence entry (completion report, ticket #97, table "Measured"): `6:30`, `9:59`, `10:00`, `18:00` and `23:59` loaded as the whole numbers 390, 599, 600, 1080 and 1439, while `06:00`, `04:00`, `00:00`, `06:30` and `09:59` stayed text.

  The decision names "the unquoted date, the unquoted trip counts and the unquoted times". Its words do not settle the points below. Each is the build's reading of the decision (ticket #97): the code has chosen, and the point is Ahmad's to confirm.
  - **`day_start` is one of the unquoted times.** The question on ticket #66 showed only a bin.
  - **For a time, the reason stands in place of the reason that the value is not `HH:MM`,** not beside it.
  - **Each unquoted trip count gets a reason of its own,** not one for the row.
  - **A bin gets one such reason,** not one for each end, and gets it whether or not `day_start` is usable. The checks of the bin's two times end at the first of its start and end that is a whole number; the bin's share is still read and checked. So after an unquoted start the end is not read: an end that is text but no time, such as `"25:00"`, gets no reason until the start is quoted. With a usable `day_start`, a start that is text but no time keeps its reason beside the bin's; without one, the gate checks no bin's times, so that start gets no reason. By the code, and pinned by no test, a bin with an unquoted start or end gets no reason for its width or for straddling `day_start` either. For such a bin the gate therefore does not return every reason at once. Before this rule too, a bin's checks ended at its first value that is no time.
  - **A whole number is an integer as YAML loaded it, and `true` is not one.** A `true` as a trip count, as `day_start` or as a bin's start or end keeps the reason it had, and is not told to quote.
  - **A number written as a number gets the same reason.** Once loaded, `day_start: 600` cannot be told from `day_start: 10:00`, nor a bin's `1080` from `18:00`, so each is told to quote the time.
  - **A date with a time of day counts as a date.** By the code, `date: 2026-12-20 10:00:00` gets the date's reason too. No test pins it; the scratch probe named above measured it.
  - **Only a value that YAML loaded as a date or as a whole number gets one of these reasons.** An unquoted time that stays text, such as `06:30`, is read as the time it is. By the code it gets no reason; no test pins it.
- **No key value that names nothing** (point 4). In a row of `trips_per_day`, `purposes` or `modes`, each of the five key fields that the row's `key` holds must have a value that a person or a household can have: for `age_band`, a band from `0-4` to `85+`; for `labour_status`, `employed`, `unemployed`, `outside` or `not_working_age`; for `sex`, `female` or `male`; for `owns_car` and `owns_motorcycle`, `true` or `false`. These are the values whose combinations "One row for every traveller" above walks, and the code holds them in one place for this rule and for "One row for every traveller" (`KEY_VALUES` in `config.py`). A value that equals none of its field's values is refused, whether or not other rows cover every traveller. For a second row of `trips_per_day` keyed `{sex: femal}` the reason is `trips_per_day[1]: key sex is 'femal', which names nothing: no person or household has that value (sex is one of: female, male)`. The block, the row's index, counted from 0, the field, the value and the list of the field's values vary. The value is shown as Python prints it, so text is in single quotes and null is `None`. One case differs, by the code and pinned by no test: a value that holds a whole number of more than 4300 digits, which Python refuses to print, is shown as `<a value that holds an integer too long to print>`. For an ownership field the list reads `false, true`.

  The decision names "A row whose `key` holds a value that names nothing". Its words do not settle the points below. Each is the build's reading of the decision (ticket #97): the code has chosen, and the point is Ahmad's to confirm.
  - **A value names nothing when it equals none of its field's values, as Python compares with `==`.** So a value of another type is refused like a misspelt one: `{sex: 1}`, `{sex: null}`, a list and a mapping are among the tested cases.
  - **`owns_car: 1` gets no reason,** because to Python 1 equals `true`, and 0 equals `false`. The row matches as it did before the rule. This is by the code, and the scratch probe named above measured it; no test pins it.
  - **`owns_car: "true"`, in quotes, is refused:** the text equals neither `true` nor `false`. Its reason lists `false, true` and does not say to take the quotes away, while the reasons of "Quote it" say to add them.
  - **A key value that is text and holds `TODO(calibration)` is passed over.** It has its `TODO(calibration)` reason already.

**Not covered by these two rules.** Three cases near them are outside both rules: the first two behave as they did before ticket #97, the third ends as ticket #102 left it, and this design does not rule on them. Whether any of them should be refused is Ahmad's to decide. Each was measured in the same scratch probe (completion report, ticket #97, table "Measured": not an evidence entry), and no test of the two rules pins it:
- **Real key values that no traveller matches,** such as a row for `unemployed` beside the row for `employed` under the `who_travels` rule `employed_only`: no reason, and trips are written.
- **A number that is not whole where a time belongs,** such as `18:00.5`, which loads as 1080.5: it keeps the reason that it is not `HH:MM`, and is not told to quote.
- **An unquoted date that does not exist,** such as `2026-02-30`: the loader stops on it before the gate runs, so the gate gives no reason. Since ticket #102 the build ends as a refusal of the file (exit 2, invalid input), with a message that names the file, the date and its line; before, it ended with a traceback (exit 1). That ending is the loader's, for a file it cannot load, and the tests of ticket #102 in `test_pop_yaml_loader.py` hold it. It is no gate rule: whether the rule "Quote it" should reach such a date is still Ahmad's to decide.

**Three outcomes** (completion report, deviation 6):
- **A failed gate is not an error.** The build goes on, and exits 0 unless something else stops it. It writes households and persons, no trips, and records each reason in `checks.json` and the manifest (R3.2). The gate fails when:
  - no `--trip-model` is given, with the one reason `no trip model given`; or
  - the model given breaks a rule of the gate: any rule in the three lists above, a mistyped block that gets a reason included, or one of the further rules that `config.gate` applies and this design does not list.
- **An invalid model stops the build (exit 2),** before anything is generated. The model is invalid when:
  - the file is not YAML; or
  - it holds a key the model's shape does not have, misspelt or extra. Unknown keys are looked for at the top level, in `approval`, `who_travels` and `destination`, and in every row of `sources`, `trips_per_day`, `purposes`, `modes` and `depart_profiles`. They are reported whatever else is wrong, so a typo such as `destinaton:` stops the build even when gate rules fail too, and never quietly gives no trips; or
  - it meets every gate rule but does not fit the model's shape. This check runs only on a model with no other reason against it. By the code, a `who_travels` or a `destination` that has its `source` but no `rule` (absent or null) ends here when nothing else is wrong with the model: the gate checks a rule only when one is given, and the shape requires one. When the block itself is absent or empty, or a gate rule fails elsewhere, the model fails the gate instead (exit 0, or exit 2 if it also holds an unknown key), and no reason names the missing rule.

  The model's shape is the typed `TripModel` of `config.py`: the keys of the schema above, plus an optional top-level `note` and `who_travels.age_bands`.
- **A missing input stops the build (exit 3),** before anything is generated: `--trip-model` names a file that does not exist.

**Generation**, past the gate. For each person whom `who_travels` selects:
1. Draw a trip count (`trips:<code>`).
2. Draw purposes (`purpose:<code>`) and departure times (`depart:<code>`). Each departure is uniform within its bin, in whole seconds, from the bin's mapped start up to but not including its mapped end. The two ends are mapped as in the gate: a start before `day_start`, and an end at or before it, to t + 86,400 (completion report, deviation 7).
3. Sort the person's departures, and number the trips in that order. Equal seconds keep their draw order.
4. Draw the mode from the household's ownership (`mode:<code>`). A mode that maps to no vehicle class gives `vehicle_class` null. Who may drive (for example a licensing age) is a block keyed on age, so it needs a citation (OQ-9).
5. Draw destinations by the rule (`dest:<code>`). Trip 1 starts at home; each later trip starts at the previous destination. With `return_home`, the last trip of a person with two or more trips goes home; a single trip is never home to home.
6. Nothing limits concurrent use of one household car. M4b sees the result, and OQ-9 can add a rule.

**What the model cannot do.** The schema has no field that sets style, and style is not a trip attribute.

**Fixtures.** Tests use `sim/tests/fixtures/pop/trip-model-synthetic.yaml`, approved by `synthetic fixture`, with invented values.

## 8. Lineage (R4.1)

`lineage.json` holds the lineage, serialised with `sort_keys`. The same text goes in each Parquet field's metadata under the key `lineage`. For example:

```json
{"households.income_rm_per_month": {"source": "hh_income_district", "year": 2024,
   "method": "log-normal fitted to the district mean and median; independent of household size and labour (D15)",
   "scope": "citizen households only; applied to all households (OQ-12)",
   "substitutions": {"Kuala Lumpur": "hh_income_state", "Putrajaya": "hh_income_state"}},
 "households.home_lon": {"source": "polygons", "sha256": "…", "network": "klang-valley/v1",
   "extract_sha256": "…", "method": "uniform within the district polygon (OQ-7 a)"},
 "persons.driving_style": {"source": null, "method": null, "empty_because": "OQ-6: no published shares chosen"}}
```

- Every column has an entry.
- An id column says `generated`.
- An empty column says why it is empty.
- A column built on an assumption names it.

## 9. Bundle (R4)

```
inputs/population/<region>/<version>/
  households.parquet, persons.parquet, trips.parquet (only past the gate)
  manifest.json     {"region", "version", "data_year", "seed", "sample_fraction", "simkit_version", "code_sha256",
                     "polygons": {"sha256", "network", "extract_sha256"},
                     "rows": {table: n}, "trips": {"written": bool, "reasons": [str]},
                     "row_hashes": {table: sha256}, "sha256": {file: sha256 for every file below}}
  lineage.json, checks.json, ATTRIBUTION.txt
  inputs/settings.yaml, inputs/sources.yaml, inputs/trip-model.yaml (when given)
```

- **Writing.** The bundle is written to a temporary folder beside the target, then renamed. An existing version is refused at step 1, and again at step 7 (R4.3).
- **Manifest.**
  - It has no timestamps and no paths. `trips.reasons` is sorted.
  - `manifest.json`, `checks.json` and `lineage.json` are written as UTF-8 JSON with `sort_keys`, an indent of 2 and a final newline.
  - `code_sha256` hashes the simkit code that shapes the bundle: every `*.py` file of `simkit/pop`, plus `simkit/rng.py`, `simkit/timewin.py`, `simkit/outputs/rowhash.py`, `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`, sorted by POSIX path relative to the `simkit` package, in code-point order, each contributing that path in UTF-8, a newline, its length in bytes as a decimal number, a newline, then its bytes. Compiled `.pyc` files are never included: their headers carry timestamps.
    - **Changed on 10 Dec 2026** (completion report, "Proposed spec or rule changes"): the last four files are new. `simkit/pop` uses each of them. `_clean` of `simkit/outputs/rowhash.py` is part of the row hash. `simkit/models.py` holds base types of the settings and sources models (`Name`, `Sha256`, `Strict`). `simkit/errors.py` holds the failure classes and their exit codes. `simkit/__init__.py` holds the version the manifest records as `simkit_version`.
    - **Why**, in the completion report's words: "Today a change there would alter `row_hashes` or behaviour without changing `code_sha256`. The manifest would still differ, so D14's check holds; only the diagnosis is weaker."
    - **The cost:** `simkit/models.py` and `simkit/errors.py` are shared files that other modules edit (by `git log`, M2 wrote both; since then M5b has changed the first, and M3 and M4 the second, as has M5a), so once task 15 is built, any edit to them changes `code_sha256`, and with it the manifest's SHA-256, even an edit that leaves the population as it was; D14's rebuild from the same commit still matches.
    - **The value changes.** For the same commit, this definition gives another value than the first one did. No file in the repository holds a value, so nothing is rewritten.
    - **The code follows in task 15.** Until that task is built, `bundle.code_sha256` hashes only the first definition's files: every `*.py` file of `simkit/pop`, `simkit/rng.py` and `simkit/timewin.py`. Task 13 waits for task 15, so that the first real manifest carries the value defined here (R4.3).
    - **Not hashed:** `simkit/outputs/__init__.py`, which Python runs when `simkit/outputs/rowhash.py` is imported. It holds one docstring line and no code.
  - Two builds from the same commit write the same manifest bytes (R4.4, D14). An image built from the same commit has the same pinned base and hash-pinned packages, so the same pyarrow and zstd write the same Parquet bytes. Only a different pyarrow could change the file SHA-256s; the row hashes would still agree.
  - Timings, memory, the CPU architecture and the CPU's FMA/AVX flags go to the work folder's `build-metrics.json`, outside the bundle, to diagnose a mismatch.
- **Row hash** (`rowhash.py`). It is M2's definition: SHA-256 over one JSON line per row, in schema column order, lines joined by "\n". It runs over the rows in file order, in batches of 65,536 rows, carrying the join across batches. A test shows it equals M2's `row_hash` on a small table already in that order.
- **Parquet.** zstd compression, one row group per district (trips: several, of at most 1,000,000 rows).
- **Upload** (`AWS_REGION=<stage region> sim/tools/upload_population.sh <stage> <store> <region> <version> <manifest-sha256>`, R4.5). The header says agents never run it. In order, it:
  1. refuses a version not of D13's form (`<3 letters>-<4 digits>-v<N>`, N from 1, no leading zero);
  2. refuses unless the store's `manifest.json` has the SHA-256 given, the one in Kiro's evidence (D14);
  3. reads only the manifest's top-level `sha256` object, never `row_hashes`, `code_sha256` or `polygons`, and refuses unless every file it lists is present with that hash;
  4. refuses any file in the bundle folder that the manifest does not list, apart from `manifest.json`;
  5. finds the bucket from the `BucketName` output of the `sumo-sim-<stage>-data` stack, as `infra/scripts/upload-golden-inputs.sh` does;
  6. checks the version's `manifest.json` with `aws s3api head-object`, and goes on only when the answer says 404 Not Found. A 403, a network error or an existing manifest stops it. The role it runs under needs `s3:ListBucket`, or a missing key answers 403;
  7. for every other file: skips a key whose ETag equals the file's MD5 (a single-part upload), stops on a key holding other bytes, and otherwise uploads with `put-object --if-none-match '*'`;
  8. uploads `manifest.json` last.

  Its test runs it against a stub `aws` placed first on `PATH`, with the environment sealed: every `AWS_*` variable removed, `AWS_CONFIG_FILE` and `AWS_SHARED_CREDENTIALS_FILE` pointed at an empty file, `AWS_EC2_METADATA_DISABLED=true`, `HOME` a temporary folder, and `command -v aws` asserted to be the stub. On this Windows host it runs in `host_checks.sh`'s container, which has no AWS CLI and no credentials.

## 10. Size and memory

The Klang Valley at fraction 1.0 has about 9 million persons; the Kiro run (task 13) reports the 2024 figure. Each district is generated, checked and written in turn, so memory holds one district. The largest is Petaling, about 2.4 million persons and 0.65 million households, held column by column as lists and integer-code arrays.

The evidence records wall time, peak memory and rows per district. Building every person is OQ-2's default; a smaller fraction is a setting.

## 11. Checks (R5) and `checks.json`

Each check says whether it is **independent** (it can catch a real problem) or **by construction** (exact unless the code is wrong). The example shows the shape only: every figure in it is a placeholder (`0`, `0.0`), not a result and not a published value.

```json
{"region": "klang-valley", "version": "klv-2024-v1", "all_passed": true,
 "checks": [
  {"name": "match_cells", "kind": "by construction", "passed": true, "threshold": {"cell": 0},
   "measured": {"cells": 288, "cells_off": 0}},
  {"name": "match_totals", "kind": "independent", "passed": true, "threshold": {"district_total": "rounding bound"},
   "measured": {"Petaling": {"generated": 0, "published": 0, "bound": 0}}},
  {"name": "forbidden_columns", "kind": "independent", "passed": true,
   "measured": {"dropped_at_import": ["ethnicity"], "in_bundle": []}},
  {"name": "household_size", "kind": "by construction", "passed": null,
   "measured": {"Petaling": {"generated_mean": 0.0, "source_mean": 0.0}}},
  {"name": "relative_poverty", "kind": "independent", "passed": null,
   "measured": {"Sepang": {"below_half_national_median": 0.0, "below_half_district_median": 0.0, "published": 0.0}}},
  {"name": "absolute_poverty", "kind": "independent", "passed": null, "measured": "not evaluated: OQ-4"},
  {"name": "labour_working_age_base", "kind": "independent", "passed": null,
   "measured": {"Petaling": {"lfs_base": 0, "population_15_64": 0}}},
  {"name": "income", "kind": "by construction", "passed": null, "measured": {"...": "..."}},
  {"name": "labour", "kind": "by construction", "passed": null, "measured": {"...": "..."}},
  {"name": "vehicles", "kind": "by construction", "passed": null, "measured": {"...": "..."}},
  {"name": "feasibility_diversity", "kind": "by construction", "passed": null,
   "measured": {"feasibility": 0.0, "diversity": 0.0,
                "not_covered_by_any_table": ["sector x occupation", "income x household size"]}},
  {"name": "style_association", "kind": "independent", "passed": null,
   "measured": "not evaluated: driving_style is null (OQ-6)"},
  {"name": "trip_model_gate", "kind": "independent", "passed": null,
   "measured": {"trips_written": false, "reasons": ["TODO(calibration) at day_start", "approval missing"]}}]}
```

**Checks that can fail the build:**
- **`match_cells`** (by construction). Every cell must be within the cell tolerance of `round(f × 1000 × v)`; at tolerance 0 that means exact.
- **`match_totals`** (independent: it also tests DOSM's own consistency). Each district total must be within the rounding bound of `f × 1000 × T`, where T is the published total (`sex=both, age=overall`). DOSM rounds every value, T included, to 100 people, so the sum of a district's n = 36 published cells can drift from T by up to 50 × (n + 1) people. Each scaled cell is rounded again, adding up to n/2. The bound is therefore `f × 50 × (n + 1) + n/2`: 1,868 at f = 1 and 36.5 at f = 0.01.
- **`forbidden_columns`.** It runs on every table the bundle writes.

**Everything else is report-only** (`passed` null):
- Feasibility and diversity are person-weighted. At f = 1 both are 1.0 by construction; at smaller fractions diversity is measured and can fall below 1.0 where rare combinations round to zero.
- Relative poverty is computed both ways (half the national median, half the district median) against `poverty_relative`, from the fitted log-normal, Φ(ln(threshold / median) / σ), and from the generated incomes. It is the one real test of the log-normal.
- Style association is bias-corrected Cramér's V between style and each of income decile (deciles of the region's households), job (null as its own category) and age band, when style is set (OQ-13).

## 12. Silent failures that apply here (AGENTS §9; `docs/prompts.md`)

| Silent failure | Guard |
| --- | --- |
| A forbidden column arriving in a new source file | Dropped and named at import; checked again on every output table (R1.3, R5.4) |
| A district missing from a table or from the polygons file | Stops the build; no silent zero (R1.4, §3) |
| A name-map miss, such as `Hulu` vs `Ulu` | Exact names per source and year range; a miss stops the build (R1.5) |
| Source file bytes changed by a Windows checkout | `scenarios/population/.gitattributes`; hash check (R1.2) |
| Parquet field metadata (lineage) lost by a later tool | `lineage.json` carries the same text and is hashed in the manifest |
| Row order or dict order changing the population between runs | Sorted categories, sorted writes, streamed row hash, a determinism test in separate processes with different `PYTHONHASHSEED` |
| A trip before `day_start` placed at the start of the day instead of the next morning | `day_start` in the trip model; a test across midnight (R3.3) |
| Citizen-only distributions applied to everyone | Said in the lineage of every affected column (OQ-12) |
| Report-only checks read as proof | Each check states whether it is independent or by construction |
| Homes in the sea, from offshore boundaries | Reported with the vertex and try counts; OQ-7 |

## 13. Failure handling

| Failure | Step | Exit | Response |
| --- | --- | --- | --- |
| Settings, sources or trip model invalid (the trip model: not YAML, an unknown key, or one that meets every gate rule but not the model's shape; §7); name-map gap; a source missing a year, column or district; polygons not matching the districts | 1 | 2 | fix the settings, or answer the open question that names it |
| A source or polygons file missing | 1 | 3 | run the Kiro source task |
| `--trip-model` names a file that does not exist (§7) | 1 | 3 | correct the path |
| A source hash differs | 1 | 2 | a new file means a new sources entry in a reviewed PR |
| Percent shares off by more than their rounding bound | 1 | 2 | report the source; do not fix it in code |
| D8 does not fit a district (m ≤ 1, or too few heads), no log-normal fits (mean not above median), or the IPF does not converge | 3–4 | 2 | the assumption is wrong for that district: report it to Ahmad |
| Trip-model gate fails, or no `--trip-model` is given (§7) | 1 (decided); 5 (no trips written) | 0 | no trips; the reasons are in `checks.json` and the manifest |
| A failing check fails | 6 | 9 | `checks.json` in the work folder; no bundle |
| Version exists | 1, 7 | 2 | next version |
| Store write fails | 7 | 6 | temporary folder removed |

## 14. Testing

| Level | Where | What |
| --- | --- | --- |
| Unit | CI host | Each module, on the synthetic region (D7):<br>- readers check their columns, keep `overall` rows and drop forbidden columns, including `religion` and `nama` planted in test copies, but not `trace`;<br>- name keys by source id and year range, and an unknown key refused;<br>- state substitutions;<br>- `Decimal` cell rounding where float rounding would differ;<br>- the zero-truncated Poisson solve, its inversion draws, and both stops;<br>- the log-normal fit and its stop;<br>- exact vehicle counts;<br>- band-indexed point-in-polygon against a plain ray cast;<br>- IPF margins and its stop;<br>- style draws that see no attribute;<br>- the gate (§7), one failing case each: a missing `approval.by`, an invalid `day_start`, a `TODO(calibration)`, a value that is not a number, shares that do not sum to 1, a source that is unknown or incomplete, `assumption` on a block keyed on `labour_status` and on the rule `employed_only`, an unknown `who_travels.rule`, a `destination.rule` the build refuses (the case is `gravity`: completion report, deviation 4), a straddling bin, an overlap, a gap, a second depart profile for a purpose, `destination.parameters` and `who_travels.age_bands` that would be ignored, a zero-width bin, and mistyped blocks;<br>- the two rules decided on ticket #66 (§7), in `test_pop_gate_quote_and_keys.py`, where every case writes the model as its author would and reads it through the loader: an unquoted date, alone and beside another failing rule; unquoted trip counts, with a reason for each; an unquoted bin (both ends, the start, the end), with one reason and none that it is not `HH:MM`; in a bin, an unquoted time beside a text that is no time (as the start the text keeps its reason, as the end it gets none); an unquoted `day_start`; every time unquoted, with a reason for `day_start` and one for each bin; a plain whole number as `day_start` and in a bin; `true` as a trip count, as `day_start` and as a bin's start and end, which keeps the reason it had and is not told to quote; a key value that names nothing, as `sex` in `trips_per_day` (a misspelt text, whole numbers, a number that is not whole, null, a list, a mapping, and bytes written as `!!binary`), as `age_band` there, as `labour_status` in `purposes` and as `owns_car` in `modes` (the text `"true"`); the same for `sex` where no row covers the travellers, beside the gap's reason; and, for an unquoted date and for a key value that names nothing, a build that exits 0, writes no trips and records the reason in the manifest and in `checks.json`. No case has `owns_motorcycle` as the field;<br>- the synthetic fixture refused without `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL=1`;<br>- a bin that ends at `day_start` passes the gate, and its departures fall before the mapped end;<br>- the three outcomes of §7: no trip model gives no trips and the reason `no trip model given`; a misspelt or extra key raises `InvalidInput` (exit 2), also when other rules fail; a named file that does not exist raises `MissingInput` (exit 3);<br>- three further cases of §7, tested since ticket #65: a trip-model file that is not YAML stops the build (exit 2; `test_pop_yaml_loader.py`, the two tests named `…that_is_not_yaml…`); a trip model that is not a mapping gives one reason and a failed gate (`test_pop_gate_numbers.py`, the two tests named `…that_is_not_a_mapping…`); and a model that meets every gate rule but not the model's shape stops the build (exit 2; `test_pop_gate_numbers.py`, `test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input` and `test_a_build_with_a_model_that_misses_the_shape_exits_2`);<br>- `day_start` mapping;<br>- ids usable in SUMO;<br>- lineage for every column;<br>- the streamed row hash equal to M2's;<br>- the rounding bound at fractions 1 and 0.01;<br>- bias-corrected Cramér's V on hand-computed tables: 0 for an independent table, about 1 for a perfectly associated one;<br>- the relative-poverty share against the analytic Φ(ln(threshold / median) / σ);<br>- feasibility and diversity on a toy table, including a combination that rounds to zero;<br>- `code_sha256` ignores `.pyc` files (task 15 adds the cases for the four files §9 adds);<br>- `--version` of the wrong form refused;<br>- refusal of an existing version. |
| End to end | CI host | `simkit pop build` on the synthetic region:<br>- twice, in separate processes with different `PYTHONHASHSEED`, giving identical row hashes and manifest bytes;<br>- with the template trip model: no trips, and the reasons recorded;<br>- with the synthetic approved model: trips, including one past 86,400;<br>- no table in the bundle has a forbidden column;<br>- the synthetic region's cells sum exactly to its published totals. A test copy of the sources file whose total row for one district is raised by 5.0 thousand, and re-pinned, gives exit 9, `match_totals` naming that district, and no bundle. A copy raised by only 1.0 thousand still builds, which shows the bound is not too tight. |
| Upload | CI host (POSIX); this host via `host_checks.sh` | `upload_population.sh` against the sealed stub of §9: a wrong manifest hash, a tampered file, a stray file and a bad version name each stop it before any AWS call; an existing version and a 403 each stop it before any upload; a rerun skips keys that hold the same bytes and stops on other bytes; a 404 uploads every file with the manifest last |
| Real region | Kiro (task 13), then task 14 | The Klang Valley build: checks, timings and sizes in docs/60 |
| Cross-check (R7; §15; task 16) | CI host | `sim/tools/pop_crosscheck.py`, on tables the tests write into a temporary folder. Every table is invented and labelled so; no test needs a file of the dataset or the network:<br>- hashes first: a missing file exits 3; a size that differs and a SHA-256 that differs each exit 2; in each case no Parquet reader was called and nothing was written;<br>- six columns by name: a spy on the reading calls of `pyarrow.parquet` fails on a call without `columns`, on a name outside the six for a file of the dataset, and on a name outside its five for `persons.parquet`; a test file in the dataset's shape has further columns with invented names whose every value is a marker text, and neither a marker nor such a name appears in any table the tool returns, in the listing, in the report or in the tool's output; a file without one of the six exits 2 and names the file and the column; a name column that is not text, and an `age` that is not an integer column, each exit 2;<br>- `age`: a null `age` stops `compare` (exit 2); rows under 20 and over 64 are left out and counted; 24 and 25 fall in different bands, and so do 64 and 65 (in and out);<br>- the name maps: a value that a map must cover and does not hold is named with its row count; an `occupation` value that occurs only in rows that are not employed needs no entry; a null needs an entry of its own; a repeated entry; an unknown target; a district of ours that no pair maps to; a value that differs only by case or by a space is another value; an entry that matches no row is printed, not refused;<br>- the two figures on small hand-counted tables: the armed forces and `no_group` rows left out of the job mix and counted, and counted in employment by age; the nine bands and their total; both sexes, women, men; a denominator of 0 gives no share; a share that float rounding would round the other way (1 of 400 is printed as 0.3);<br>- our side: a `persons.parquet` that does not match its manifest; a `not_working_age` row aged 20 to 64; an employed row without a `job`; a `job` outside the nine; a `job` on a row that is not employed;<br>- the report: the fixed sentences, filled from the settings file; both counts beside every share; the same numbers in both files; no key named for a verdict or a threshold (§15 lists the names); two runs give the same bytes;<br>- report only: two sides that differ in every share exit 0; every file of the bundle has the same SHA-256 after a run; an `--out` that is not empty, or lies inside the bundle or the dataset's folder, is refused;<br>- not in the repository: the committed settings file's pins equal the values of requirements › R7, which the test holds; `scenarios/population/sources.yaml` has no entry with the dataset's URL or one of its hashes (skipped where `scenarios/` is absent); no file under `sim/simkit/` names the tool, its settings file or the dataset; no file of the checkout has the size and SHA-256 of one of the three;<br>- `values` on a small table: every count, nulls listed, and two runs give the same bytes; `check-maps` on a small listing: complete maps exit 0, a value without an entry exits 2 and is named, and a listing with other pins is refused;<br>- end to end: `simkit pop build` on the synthetic region (D7), then `compare` against an invented table whose places map to the synthetic region's districts;<br>- the test module imports without the tool and reads no file at import time: it skips where `sim/tools/pop_crosscheck.py` is absent (the image collects `sim/tests` and has no `sim/tools`), as `test_pop_upload.py` does. |
| Cross-check on the dataset | Kiro (tasks 17 and 19) | The listing of the dataset's values (task 17), and the report on the Klang Valley population (task 19), each in Kiro's evidence |

## 15. Cross-check against Nemotron-Personas-Malaysia (R7; report only)

Not built yet: task 16 builds it. Requirements › R7 states the dataset's identity, its three files, their sizes and their hashes, and how far they are checked. This section does not repeat them.

**What it is, and what it is not.**
- It is a tool beside the generator (D16): `sim/tools/pop_crosscheck.py`, with its settings in `sim/tools/pop_crosscheck.yaml`. It uses the standard library, `pyarrow` and `pyyaml`, and imports nothing from `simkit`.
- It compares one built population version with the dataset on two figures, the job mix and employment by age, and prints both sides. It judges nothing (R7.5).
- It is no step of `simkit pop build`. It reads no source of §4, and it writes nothing into a bundle.

**The three steps.**

```
python sim/tools/pop_crosscheck.py values --config FILE --dataset DIR --out DIR
    hashes first; then list the values of the dataset's six columns -> crosscheck-values.json (task 17; read by task 18)
python sim/tools/pop_crosscheck.py check-maps --config FILE --settings FILE --values FILE
    needs no file of the dataset: do the committed name maps cover a committed listing? (task 18)
python sim/tools/pop_crosscheck.py compare --config FILE --dataset DIR --bundle DIR --out DIR
    hashes first; the name maps; the two figures on both sides -> crosscheck.json, crosscheck.md (task 19)
```

- `--config FILE` is the tool's settings file (below).
- `--dataset DIR` is the folder that holds the three files under the paths requirements › R7 gives. It lies outside the repository (D23).
- `--bundle DIR` is a built version's folder in a local store, `<store>/inputs/population/<region>/<version>/` (§9). The tool only reads it.
- `--settings FILE` is the region's settings (§3). `check-maps` takes our district names from it. `compare` takes them from the bundle's own `inputs/settings.yaml`.
- `--out DIR` is a folder that is absent or empty, and lies neither inside the bundle nor inside the dataset's folder; otherwise the run stops (exit 2). The tool creates it and never overwrites a file, so a second run needs another folder.
- Every step runs from local files, with no network access and no AWS credentials (R7.9).

**Settings (`sim/tools/pop_crosscheck.yaml`).**

```yaml
dataset:                 # each value as requirements › R7 gives it; task 16 copies them, and a test compares them
  name: <as requirements R7 gives it>
  version: <as requirements R7 gives it>
  by: <as requirements R7 gives it>
  licence: <as requirements R7 gives it>
  url: <as requirements R7 gives it>
  commit: <as requirements R7 gives it>
  files:                 # the three files, in R7's order
    - {path: <as requirements R7 gives it>, bytes: <as requirements R7 gives it>, sha256: <as requirements R7 gives it>}
maps:                    # empty until task 18 (D20); a list of entries, so that a null can be an entry's value
  sex: []                # {value: <the dataset's value, or null>, to: female | male}
  places: []             # {state: <value or null>, district: <value or null>, to: <one of our district names> | outside}
  labour_status: []      # {value: <value or null>, to: employed | not_employed}
  occupation: []         # {value: <value or null>, to: <one of our nine job groups> | armed_forces | no_group}
```

- A pin that is null or missing is refused (exit 2), as §4 refuses a null hash.
- The six column names are a constant of the tool, not a setting.
- "Our district names" are the `name` of each district in the region's settings (§3), such as `Hulu Langat`.
- "Our nine job groups" are the `occupation` values of `wages_occupation` without `overall`, as `kiro-runs/42/inspect.txt` lists them: `agriculture`, `clerical`, `craft`, `elementary`, `managers`, `operators`, `professionals`, `service_sales` and `technicians`. The tool holds them as a constant.

**Hashes first (R7.2).** `values` and `compare` both start this way. For each of the three files, in the settings' order:
1. the file exists, or the run stops (exit 3);
2. its size in bytes equals the pin, or the run stops (exit 2);
3. its SHA-256 equals the pin, or the run stops (exit 2), naming the file and both hashes.

All three files pass all three checks before a Parquet reader opens any of them. On a failure nothing is written: no listing and no report.

**Six columns, by name (R7.3).**
- One constant holds the six names: `sex`, `age`, `state`, `district`, `occupation` and `labour_status`.
- Each file is opened with `pyarrow.parquet.ParquetFile`. The six names must be in its schema. If one is missing, the run stops (exit 2) and names the file and the missing columns.
- Every call that reads rows passes `columns=` with names from that constant, and no call reads without it. One function of the tool reads the dataset, so there is one place to check.
- **What the footer is.** Opening a Parquet file reads its footer. The footer lists every column's name and type, and it may hold the smallest and the largest value of each column chunk. The tool takes from it the six columns' types and the row counts. It prints and keeps nothing else of it: no other column's name, type or value appears in a listing, a report, a message or the tool's output.
- **Types.** The ticket names the columns, not their types. The tool takes the five name columns only as text (plain or dictionary-encoded) and `age` only as an integer column. Another type stops the run (exit 2) and is named with its file and column. The spec is then revised with what that message shows.
- **How a test shows it** (§14):
  - a spy on the reading calls of `pyarrow.parquet` fails on a call without `columns`. For a file of the dataset it also fails on a name outside the six; for `persons.parquet`, on a name outside the five of "Our side" below;
  - a test file in the dataset's shape has further columns, with invented names, whose every value is a marker text. Neither a marker nor such a name appears in any table the tool returns, in the listing, in the report or in the tool's output.

**`age`.**
- An `age` from 20 to 24 falls in `20-24`, and so on in steps of five to 60 to 64 in `60-64`.
- Rows with an `age` under 20 or over 64 are left out and counted.
- `values` counts the rows with no `age`. `compare` stops on one (exit 2) and names the file and their number: the ticket describes every row as an adult aged 20 to 95, so a row without an age is a departure, and the spec is revised first.

**Our side.** `compare` reads three files of the bundle:
- `manifest.json`: the region, the version, `sample_fraction`, and the SHA-256 it records for each of the other two files. The tool hashes both files and stops on a difference (exit 2). It also takes the SHA-256 of `manifest.json` itself, for the report.
- `inputs/settings.yaml`: the district names, and nothing else.
- `persons.parquet`: the columns `district`, `sex`, `age_band`, `labour_status` and `job`, by name, one row group at a time (§9 writes one row group for each district), so memory holds one district.

It checks what §6's "Tables" promise, and stops (exit 2) on anything else, naming the value and its row count:
- a `district` that is not one of the settings' districts, a `sex` other than `female` and `male`, an `age_band` that is not one of the eighteen bands, or a `labour_status` that is not one of the four values;
- a person aged 20 to 64 whose status is `not_working_age`;
- an employed person without a `job`, a `job` on a person who is not employed, or a `job` outside the nine.

**The name maps (D20; R7.7).**
- Values are compared exactly. There is no case folding, no trimming and no fuzzy matching, so a value that differs by a capital letter or a space is another value.
- What each map must cover:
  - `sex`, `places` and `labour_status`: every distinct value in the whole dataset, a null included. For `places` a value is the pair of `state` and `district`;
  - `occupation`: every distinct value, a null included, that occurs in a row whose `labour_status` maps to `employed`.
- A value that a map must cover and does not hold stops the run (exit 2) and is named with its row count. `values` uses no map, so only `check-maps` and `compare` stop this way.
- In `sex` and in `labour_status`, a null, or a value that fits neither of the map's two targets, goes to Ahmad before an entry is written for it, and the task waits.
- A repeated entry, or a target that the map does not have, stops the run (exit 2). The targets of `places` are the settings' district names and `outside`.
- Each of our districts must be the target of at least one pair, or the run stops (exit 2). Several pairs may map to one district.
- An entry that matches no row is printed in the report. It is not refused.
- `check-maps` applies the same rules to a committed listing in place of the files. It also refuses a listing whose dataset pins differ from the settings file's (exit 2).
- **Who fills the maps, and who reviews them** (compare D3). Whoever builds task 18 fills them. Each entry's value is copied from task 17's listing, never typed from memory or taken from the dataset's documentation. A reviewer who did not fill them checks each entry against the listing before the pull request opens. A value whose place its own words do not settle goes to Ahmad, and the task waits.
- **When task 18 stops before filling anything:** among the `occupation` values of the rows that it reads as employed there are not ten job groups, or none of them reads as the armed forces, or a district of ours has no pair. The spec is then revised, or Ahmad answers, first.

**What `values` lists** (`crosscheck-values.json`). Nobody in the AIOps loop has seen the dataset, so the first step shows what the maps and this design need:
- the dataset's identity and pins from the settings file, and the credit sentence of the report;
- each file's row count and the six columns' types as the file gives them, and the total row count;
- for `age`: the number of rows without one, and the smallest and the largest value;
- every distinct value with its row count, a null included: of `sex`, of the pairs of `state` and `district`, of `labour_status` and of `occupation`;
- every distinct pair of `labour_status` and `occupation` with its row count, so that whoever fills the maps can see which statuses carry job groups.

Lists are sorted, and the file has no timestamp and no path of the host, so two runs write the same bytes. From the listing a reader must be able to tell which `labour_status` values mean employment, which `occupation` values are the ten groups and which of them is the armed forces, and which pairs are our eight districts.

Task 17's worker compares three things with ticket #76's words ("150,000 synthetic adults aged 20 to 95"): the total row count, the smallest and the largest `age`, and the number of rows without an `age`, which should be none. On a difference the worker reports it and stops. It judges nothing else in the listing.

**The two figures.** Both sides go through the same counting and the same printing. Only the reading differs, and the mapping to the common names.

| | Our side (`persons.parquet`) | The dataset's side |
| --- | --- | --- |
| Rows that count, for both figures (R7.6) | rows with `age_band` from `20-24` to `60-64`; every row of a bundle lies in the region's districts | rows whose pair of `state` and `district` maps to one of our districts, and whose `age` is from 20 to 64 |
| The sex lines (D18): `both`, `female`, `male` | `both` is every such row; the other two go by `sex` | `both` is every such row; the other two go by what `sex` maps to |
| An employed row | `labour_status` is `employed` | `labour_status` maps to `employed` |
| Job mix, denominator | the employed rows | the employed rows whose `occupation` maps to one of the nine job groups |
| Job mix, numerator, for each of the nine job groups | the employed rows with that `job` | the employed rows whose `occupation` maps to that group |
| Job mix, left out and counted | none: every employed row has one of the nine (checked above) | the employed rows that map to `armed_forces`, and those that map to `no_group` (D19, D20) |
| Employment by age, denominator, for each of the nine bands and for `20-64`, all nine together (D17) | the rows in the band | the rows whose `age` falls in the band, whatever their `labour_status` |
| Employment by age, numerator | those of them that are employed | those of them that are employed |

- **Where the sides cannot be computed alike, and what is done.**
  - Our `job` has nine groups, and the dataset has ten, the armed forces included (ticket #76). The armed forces are left out of the dataset's job mix, numerator and denominator, and counted (D19). In employment by age they count like any other row.
  - Our `labour_status` has four values. Three of them occur at ages 20 to 64: `employed`, `unemployed` and `outside`; `not_working_age` is given only outside 15 to 64. The figure asks only whether a person is employed, so `unemployed` and `outside` count together as not employed on our side. On the dataset's side the map sends each value to `employed` or `not_employed`. Which of the dataset's values mean employment is not known here: task 17 lists them, and task 18 maps them.
- **The lines.** The job mix has 27 lines: three sex lines times nine job groups. Employment by age has 30: three sex lines times nine bands and their total.
- **Printing a share (D21).** One function serves both sides. It takes the two counts and gives the share as a percentage with one decimal, computed in `Decimal` and rounded half up. With a denominator of 0 it gives no share. The JSON holds a share as text, such as `"0.0"`, or null for no share.

**The report (D21; R7.8).** `compare` writes two files into `--out`: `crosscheck.json`, and `crosscheck.md` with the same numbers. Both are UTF-8 with LF line ends; the JSON is written as §9 writes its JSON files (`sort_keys`, an indent of 2, a final newline). Neither holds a timestamp or a path of the host, so two runs on the same inputs write the same bytes.

The fixed text, sentence for sentence. Words in angle brackets come from the settings file's `dataset` block:
1. "This report compares one population version of this project with the dataset <name> on two figures: the job mix, and employment by age."
2. "The dataset: <name>, version <version>, by <by>, licence <licence>. Source: <url>, commit <commit>."
3. "The dataset is derived from DOSM statistics: this project's ticket #76 describes it as built from DOSM statistics by a proprietary model."
4. "Agreement with the dataset is not independent proof that this population is right."
5. "A difference is a reason to look at DOSM's own table, not a fault in this population."
6. "The figures on the dataset's side are this project's counts from six of its columns (sex, age, state, district, occupation, labour_status). No other column of the dataset was read."
7. "This report sets no threshold and gives no verdict. No figure in it may enter M5a's settings, sources or trip model."

Sentence 2 is the credit (D21), and the listing of `values` carries it too. Sentences 4 and 5 are the two cautions of R7.8.

What stands beside the shares, so that a reader can judge them:
- each share's numerator and denominator, on both sides;
- our region, version and `sample_fraction`, and the SHA-256 of our `manifest.json`;
- our rows aged 20 to 64 in each district;
- the dataset's rows in each file and in total, and its rows aged 20 to 64 in each of our districts;
- the dataset's rows left out, counted in this order so that the counts add up to the total: outside our districts; then, inside them, under 20; then over 64;
- for each sex line, the employed rows that map to `armed_forces` and those that map to `no_group`;
- the map entries that matched no row.

The shape of `crosscheck.json`. As in §11, the example shows the shape only: every figure in it is a placeholder (`0`, `"0.0"`), not a result. Lists are cut short with `…`.

```json
{"text": ["<sentence 1>", "…", "<sentence 7>"],
 "dataset": {"name": "…", "version": "…", "by": "…", "licence": "…", "url": "…", "commit": "…",
             "files": [{"path": "…", "bytes": 0, "sha256": "…", "rows": 0}], "rows": 0},
 "population": {"region": "klang-valley", "version": "klv-2024-v1", "sample_fraction": "1.0", "manifest_sha256": "…"},
 "columns_read": {"dataset": ["sex", "age", "state", "district", "occupation", "labour_status"],
                  "population": ["district", "sex", "age_band", "labour_status", "job"]},
 "rows": {"population": {"aged_20_64": {"Gombak": 0, "…": 0}},
          "dataset": {"aged_20_64_in_our_districts": {"Gombak": 0, "…": 0},
                      "left_out": {"outside_our_districts": 0, "under_20": 0, "over_64": 0}}},
 "job_mix": [{"sex": "both", "job": "agriculture",
              "population": {"count": 0, "of": 0, "share_percent": "0.0"},
              "dataset": {"count": 0, "of": 0, "share_percent": "0.0"}}, "…"],
 "job_mix_left_out": [{"sex": "both", "armed_forces": 0, "no_group": 0}, "…"],
 "employment_by_age": [{"sex": "both", "age_band": "20-24",
                        "population": {"count": 0, "of": 0, "share_percent": "0.0"},
                        "dataset": {"count": 0, "of": 0, "share_percent": "0.0"}}, "…"],
 "map_entries_unmatched": []}
```

No key and no line says pass or fail, and there is no threshold anywhere. A test asserts that no key is named `passed`, `failed`, `threshold`, `tolerance`, `difference` or `verdict`. `crosscheck.md` has the seven sentences, the counts above, and one table for each figure: a line for each sex line and group, with the count, the denominator and the share of each side, and no column of differences.

**What the cross-check cannot do** (R7.4, R7.5, R7.10).
- `simkit pop build` cannot read it: the tool, its settings and the dataset lie outside the `simkit` package, and no file under `sim/simkit/` names them (a test checks).
- It writes into no bundle: `--out` is refused inside one, and the tool opens the bundle's files only for reading.
- `checks.json` and the manifest do not change, and `code_sha256` (§9) does not either, because no file of the tool lies under `sim/simkit/`.
- Nothing it prints goes into the settings, the sources or the trip model. That is a rule for people and reviews (R7.10); no code enforces it.

**Silent failures that apply here** (compare §12).

| Silent failure | Guard |
| --- | --- |
| A file that is not the pinned dataset, or a later revision of it | Size and SHA-256 of all three files before any is opened (R7.2) |
| A spelling that matches nothing, so that a district's or a job group's rows drop out and the shares still look plausible | Every value that a map must cover needs an entry; each of our districts needs a pair; rows left out are counted and printed (R7.7) |
| A text column read along with the six | `columns=` on every read, the spy and the marker test (R7.3) |
| The report read as proof, or a difference read as a fault | Sentences 4, 5 and 7; no verdict, no threshold, exit 0 whatever the sides show (R7.5, R7.8) |
| A population other than the one task 14 recorded | The report prints the SHA-256 of our `manifest.json`; task 19 compares it with the recorded one |
| A share judged without its base | Both counts beside every share (R7.8) |

**Failure handling**, in §13's form (D22).

| Failure | Step | Exit | Response |
| --- | --- | --- | --- |
| A file of the dataset is missing | `values`, `compare` | 3 | fetch it again, as task 17 does |
| A size or a SHA-256 differs from its pin | `values`, `compare` | 2 | it is not the pinned dataset: report it; do not change a pin |
| The settings file is invalid: a pin null or missing, a repeated map entry, a target the map does not have | every step | 2 | fix the settings file in a reviewed PR |
| A file lacks one of the six columns, a name column is not text, or `age` is not an integer column | `values`, `compare` | 2 | report it; the spec is revised with what the message shows |
| A row has no `age` | `compare` | 2 | report it; the spec is revised first |
| A value that a map must cover and does not hold, or a district of ours that no pair maps to | `check-maps`, `compare` | 2 | task 18 adds the entry from the listing, or asks Ahmad |
| The listing's pins differ from the settings file's | `check-maps` | 2 | list the values again (task 17) |
| The tool's settings file, the region's settings, the listing or a file of the bundle is missing | every step | 3 | correct the path, or build the population first (task 13) |
| `persons.parquet` or `inputs/settings.yaml` does not match the manifest, or `persons.parquet` holds a value §6 does not have | `compare` | 2 | the bundle is not what the build wrote: report it |
| `--out` is not empty, or lies inside the bundle or the dataset's folder | `values`, `compare` | 2 | name another folder |
| The listing or the report cannot be written | `values`, `compare` | 6 | what was written is removed |
| The two sides differ, by any amount | `compare` | 0 | not a failure: the report shows both sides, and Ahmad reads it |

**Not stated here, and who establishes it.** No job of the AIOps loop has opened the dataset, and this design makes nothing up about it:

| Not stated | Who establishes it |
| --- | --- |
| The values of `labour_status`, and which of them mean employment | Task 17 lists them; task 18 maps them; Ahmad, where the words do not settle it |
| The names of the ten job groups, and which is the armed forces | Task 17 lists them; task 18 maps them |
| The spellings of the sexes, the states and the districts, beyond the ticket's `W. P. Kuala Lumpur` and `Ulu Langat`, and which column holds each of those two | Task 17 lists them; task 18 maps them |
| Whether a name column holds nulls | Task 17's listing counts them |
| The types of the six columns | The tool checks them and stops on a surprise; task 17's listing shows them |
| The address of each file | The worker issue of task 17 names it (D23) |
