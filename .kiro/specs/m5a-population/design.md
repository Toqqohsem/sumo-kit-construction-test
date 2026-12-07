# M5a Population generator: design

Stage 40 (plan, part 1). This design implements the requirements (R…), decisions (D1–D15) and open questions (OQ-1–OQ-19) in `requirements.md`. Table and column facts come from requirements › Source facts, checked on 7 Dec 2026. The Kiro source task (task 11) confirms them on the files themselves, and the build stops on any difference (R1.4).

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
     names: {default: "W.P. Kuala Lumpur", amenities_2024_t3_8: "Kuala Lumpur"},
     state_tables: [labour, income, poverty]}                      # D4
  - {name: "Petaling", code: pet, state: Selangor, names: {default: "Petaling"}}
  - {name: "Putrajaya", code: pjy, state: "W.P. Putrajaya",
     names: {default: "W.P. Putrajaya", amenities_2024_t3_8: "Putrajaya"}, state_tables: [labour, income, poverty]}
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
  household_size: {source: census2020_kf_district, year: 2020}                     # OQ-15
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
| `amenities_2024_t3_8` | the report's district table in Excel, https://www.dosm.gov.my/uploads/release-content/file_20260330112356.xlsx (Table 3), checked against the PDF, https://www.dosm.gov.my/uploads/release-content/file_20260330113350.pdf (Table 3.8, pp. 86, 88) | `transcribed` |
| `census2020_kf_district` | https://www.dosm.gov.my/portal-main/release-content/key-findings-population-and-housing-census-of-malaysia-2020-administrative-district (the table with average household size) | `transcribed` |

"The Parquet link on <page>" is the page's own download link. Kiro copies it from the page and reports it; it does not choose a source.

**Transcribed tables** are CSV with the header `district,measure,value,unit`:

| Source | `measure` | `unit` |
| --- | --- | --- |
| `amenities_2024_t3_8` | `households_owning_car` | `percent_of_households` |
| `amenities_2024_t3_8` | `households_owning_motorcycle` | `percent_of_households` |
| `census2020_kf_district` | `average_household_size` | `persons` |

- Values are written as printed, with the same decimals.
- `district` is spelled as printed; the settings' name map maps it.
- The provenance lives in `sources.yaml`, not in the CSV.

**Licence.** Every source must carry a licence. The bundle's `ATTRIBUTION.txt` lists each source with its publisher, URL and licence, and the polygons with "© OpenStreetMap contributors; ODbL 1.0" and the network version they came from. If a report states no reuse licence, task 11 reports it and task 12 asks Ahmad before the file is used.

## 5. Import (R1)

1. **Hashes.** Hash every file of every source the settings use. A mismatch or a null pinned hash stops the build (exit 2), naming the file and both hashes (R1.2). A missing file stops it with exit 3.
2. **Reading.** Each file is read by its shape's reader. Parquet goes through pyarrow; CSV through the standard `csv` module. Every value is parsed explicitly: integers, `Decimal` for published figures, never float guessing. A reader declares its columns and their types, and stops on any difference (R1.4). The `hh_income` reader accepts the state table's integer mean and float median.
3. **Forbidden columns (R1.3).**
   - Where an `ethnicity` column exists, the reader keeps only `overall` rows, then drops the column.
   - Then every remaining column name is split into tokens on `_`, `-`, spaces and case changes. A column is dropped if any token is in {`ethnic`, `ethnicity`, `race`, `religion`, `religious`, `name`, `names`, `bangsa`, `kaum`, `etnik`, `agama`, `nama`}, or starts with `ethnic` or `religio`.
   - No column is exempt. Tokens, not substrings, keep `trace` or `rename` from matching.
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
  1. Solve λ for the zero-truncated Poisson whose mean λ / (1 − e^−λ) equals the published average size m, by bisection in (0, m) to 1e-12. The build stops if m ≤ 1.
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
approval: {by: null, date: null}           # your name and the date you approved this version
day_start: TODO(calibration)               # HH:MM; times before it belong to the next morning (OQ-10)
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
- `approval.by` and `approval.date` are set, and `day_start` is a valid `HH:MM`.
- No `TODO(calibration)` remains anywhere.
- Every numeric leaf is a number, and every set of shares sums to 1 within 1e-9.
- Every block's `source` is either the id of an entry in `sources` (with a non-empty `citation`, `url` and `where`) or the word `assumption`.
- A block that reads age, sex, labour status, sector, job or income must name a `sources` id; `assumption` is not enough there (R3.4, OQ-19). That covers a block keyed on any of them, the `who_travels` rules `employed_only` and `by_age_band`, and any destination parameter that weights by employment or income.
- `who_travels.rule` and `destination.rule` are among the listed rules.
- Every departure bin, with both ends mapped by the `day_start` rule, ends after it starts; a bin that would straddle `day_start` is refused (split it into two).
- `gravity` parameters are named numbers with a source.
- `approval.by` is not `synthetic fixture` unless the environment variable `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL=1` is set. The tests set it, and nothing else does.

A failed gate is not an error. The build writes no trips, and records each reason in `checks.json` and the manifest (R3.2).

**Generation**, past the gate. For each person whom `who_travels` selects:
1. Draw a trip count (`trips:<code>`).
2. Draw purposes (`purpose:<code>`) and departure times (`depart:<code>`). Each departure is uniform within its bin, in whole seconds; a bin time before `day_start` is mapped to t + 86,400.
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
  - `code_sha256` hashes the generator's code: every `*.py` file of `simkit/pop`, plus `simkit/rng.py` and `simkit/timewin.py`, sorted by relative path, each contributing its path and its bytes. Compiled `.pyc` files are never included: their headers carry timestamps.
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
   "measured": {"Petaling": {"generated_mean": 0.0, "published_mean": 0.0}}},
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
| Settings, sources or trip model invalid; name-map gap; a source missing a year, column or district; polygons not matching the districts | 1 | 2 | fix the settings, or answer the open question that names it |
| A source or polygons file missing | 1 | 3 | run the Kiro source task |
| A source hash differs | 1 | 2 | a new file means a new sources entry in a reviewed PR |
| Percent shares off by more than their rounding bound | 1 | 2 | report the source; do not fix it in code |
| D8 does not fit a district (m ≤ 1, or too few heads), no log-normal fits (mean not above median), or the IPF does not converge | 3–4 | 2 | the assumption is wrong for that district: report it to Ahmad |
| Trip-model gate fails | 5 | 0 | no trips; the reasons are in `checks.json` and the manifest |
| A failing check fails | 6 | 9 | `checks.json` in the work folder; no bundle |
| Version exists | 1, 7 | 2 | next version |
| Store write fails | 7 | 6 | temporary folder removed |

## 14. Testing

| Level | Where | What |
| --- | --- | --- |
| Unit | CI host | Each module, on the synthetic region (D7):<br>- readers check their columns, keep `overall` rows and drop forbidden columns, including `religion` and `nama` planted in test copies, but not `trace`;<br>- name keys by source id and year range, and an unknown key refused;<br>- state substitutions;<br>- `Decimal` cell rounding where float rounding would differ;<br>- the zero-truncated Poisson solve, its inversion draws, and both stops;<br>- the log-normal fit and its stop;<br>- exact vehicle counts;<br>- band-indexed point-in-polygon against a plain ray cast;<br>- IPF margins and its stop;<br>- style draws that see no attribute;<br>- every gate rule, one failing case each;<br>- `day_start` mapping;<br>- ids usable in SUMO;<br>- lineage for every column;<br>- the streamed row hash equal to M2's;<br>- the rounding bound at fractions 1 and 0.01;<br>- bias-corrected Cramér's V on hand-computed tables: 0 for an independent table, about 1 for a perfectly associated one;<br>- the relative-poverty share against the analytic Φ(ln(threshold / median) / σ);<br>- feasibility and diversity on a toy table, including a combination that rounds to zero;<br>- `code_sha256` ignores `.pyc` files;<br>- `--version` of the wrong form refused;<br>- refusal of an existing version. |
| End to end | CI host | `simkit pop build` on the synthetic region:<br>- twice, in separate processes with different `PYTHONHASHSEED`, giving identical row hashes and manifest bytes;<br>- with the template trip model: no trips, and the reasons recorded;<br>- with the synthetic approved model: trips, including one past 86,400;<br>- no table in the bundle has a forbidden column;<br>- the synthetic region's cells sum exactly to its published totals. A test copy of the sources file whose total row for one district is raised by 5.0 thousand, and re-pinned, gives exit 9, `match_totals` naming that district, and no bundle. A copy raised by only 1.0 thousand still builds, which shows the bound is not too tight. |
| Upload | CI host (POSIX); this host via `host_checks.sh` | `upload_population.sh` against the sealed stub of §9: a wrong manifest hash, a tampered file, a stray file and a bad version name each stop it before any AWS call; an existing version and a 403 each stop it before any upload; a rerun skips keys that hold the same bytes and stops on other bytes; a 404 uploads every file with the manifest last |
| Real region | Kiro (task 13), then task 14 | The Klang Valley build: checks, timings and sizes in docs/60 |
