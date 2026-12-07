# M3 network fixtures (synthetic)

Everything here is synthetic: invented ids, names and roads, placed near Kuala Lumpur only so the UTM zone (47N)
matches the real build. No fixture is a real place, and no real OSM data is committed.

Each `<name>.net.xml` is built from `sim/tests/golden/net_build/osm/<name>.osm` through the network build's own
steps: the district's boundary relation, the per-district complete-ways clip, OSM XML for netconvert, netconvert on
`sim/simkit/net/netconvert.osm.cfg`, the header-comment strip and the left-hand assertion. The host tests read
them with no SUMO and no osmium (M3 R9.1).

| Fixture | Defect | Fails |
| --- | --- | --- |
| `clean` | none: a 1.1 km square district; a ring road; a two-way primary crossing it, cut by the district edge; a two-way secondary; a signal; a one-way street; a site's service road; a primary way outside the district, clipped away | nothing |
| `island` | a two-way primary loop connected to nothing | islands |
| `dead_end` | a two-way secondary spur ending inside the district | dead ends |
| `no_connection` | a two-way street whose two turn restrictions leave its southbound edge only the turnaround | connections |
| `stuck` | a primary way tagged `maxspeed=0.2`: vehicles crawl below 0.1 m/s, count as waiting, and teleport | the test run |

Rebuild after changing `sim/tools/make_net_fixtures.py` or the options file, then commit the result:

```
python sim/tools/make_net_fixtures.py
docker build -q -t simkit:dev sim
docker run --rm --network none -v "$PWD/sim/tests:/t" -v "$PWD/sim/tools:/tools:ro" simkit:dev \
  python /tools/check_net_fixtures.py /t --write
```

Check that the committed files equal a fresh build (M3 task 3's verification): the same command without `--write`,
with `/t` mounted read-only.
