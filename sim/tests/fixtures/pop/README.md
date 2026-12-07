# M5a synthetic region (invented test data)

**Everything here is invented** (M5a D7). Synthland, its districts Alpha Vale and Beta Ridge, the states "Synth State" and "W.P. Beta Ridge", every count, income, share, polygon and the trip model are made up so that the population build can be tested before any real table is fetched. None of it is a real place or a real figure. The polygons sit near 0°N 0°E on purpose.

| File | Stands in for | Notes |
| --- | --- | --- |
| `settings.yaml` | `scenarios/population/klang-valley.yaml` | Beta Ridge plays a federal territory: it takes labour, income and poverty from state tables (D4), and has its own spelling in the transcribed tables |
| `polygons.geojson` | M3's `region.geojson` | Alpha Vale has a hole; Beta Ridge is a MultiPolygon of two parts |
| `trip-model-synthetic.yaml` | an approved trip model | approved by `synthetic fixture`, which the gate refuses unless `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL=1` (tests only) |
| `tables/population_cells.csv` | `population_district` | male and female cells only; the test helper adds the `both` and `overall` rows (their sums) and an ethnicity breakdown, so the Parquet it writes has the published shape |
| `tables/lfs_district.csv` | `lfs_district` | includes a 2019 row spelled `Hulu Alpha`, for the year-range name key |
| `tables/lfs_state_sex.csv`, `employment_sector.csv`, `wages_occupation.csv`, `hh_income*.csv`, `hh_poverty*.csv` | the tables of the same names | the state income table stores the median as a float, as the real one does |
| `tables/amenities.csv`, `household_size.csv` | the transcribed tables | design §4's CSV vocabulary |

The test helper `sim/tests/unit/pop/popfix.py` turns the CSV tables into Parquet in a temporary folder, writes `sources.yaml` with their SHA-256s, and fills the polygons hash, so the build reads them exactly as it reads real sources.
