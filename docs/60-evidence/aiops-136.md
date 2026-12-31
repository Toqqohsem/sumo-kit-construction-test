# aiops-136: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

Ticket #136, B (criterion 6): the finished tests on the code before the change, in the copy `/tmp/aiops-136-r1/before/` of the tree as it ends, in which `sim/simkit/net/checks/graph.py`, `sim/simkit/net/checks/connections.py` and `sim/simkit/net/sites.py` are the head's (`22eac3791c4b`). An entry whose command starts `cd /tmp/aiops-136-r1/` ran on that copy of the tree, whatever its code fingerprint says: the fingerprint is the worktree's. E1: the copy's three code files equal the head's (lines 1 to 6, in pairs), the three test files that this ticket changes equal the worktree's (lines 7 to 12, in pairs), and so does the list of the hashes of every `.py` file of `sim/tests/unit/net/` (lines 13 and 14). E2: on that copy the net tests exit 1 with `30 failed, 130 passed`. The 30 `FAILED` lines are 30 of the 36 ids of the 15 new tests; the other six ids are the pins of part C; no test that existed before fails. In the full log 29 of the 30 fail on an `AssertionError` and the gate walk on the `InvalidInput` that the entry shows; none fails on a `TypeError` or an `AttributeError`.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-31 16:27:16 UTC · 0 s · commit `22eac3791c4b` · code `9139f411a1d2` · 14 lines · SHA-256 `2878740aacd4b36adb7be7b825eda2e2cb573f15db244f068b9409a04a071d52`

```
$ sha256sum /tmp/aiops-136-r1/before/sim/simkit/net/checks/graph.py && git show HEAD:sim/simkit/net/checks/graph.py | sha256sum && sha256sum /tmp/aiops-136-r1/before/sim/simkit/net/checks/connections.py && git show HEAD:sim/simkit/net/checks/connections.py | sha256sum && sha256sum /tmp/aiops-136-r1/before/sim/simkit/net/sites.py && git show HEAD:sim/simkit/net/sites.py | sha256sum && sha256sum sim/tests/unit/net/netfix.py /tmp/aiops-136-r1/before/sim/tests/unit/net/netfix.py sim/tests/unit/net/test_checks_graph.py /tmp/aiops-136-r1/before/sim/tests/unit/net/test_checks_graph.py sim/tests/unit/net/test_sites.py /tmp/aiops-136-r1/before/sim/tests/unit/net/test_sites.py && (cd sim/tests/unit/net && sha256sum *.py) | sha256sum && (cd /tmp/aiops-136-r1/before/sim/tests/unit/net && sha256sum *.py) | sha256sum
fb4219257a41d4b6f1d74d53cf03611ede2d1488440347feabb39d5eebb7bba2  /tmp/aiops-136-r1/before/sim/simkit/net/checks/graph.py
fb4219257a41d4b6f1d74d53cf03611ede2d1488440347feabb39d5eebb7bba2  -
97a856fe3bed573101a6305861f76af515efc51f5b62d8af34cd134cac717325  /tmp/aiops-136-r1/before/sim/simkit/net/checks/connections.py
97a856fe3bed573101a6305861f76af515efc51f5b62d8af34cd134cac717325  -
d4bce09da67391f35ef917f5026c85e45d982fe1ec0ed0841d4c1dc0712cf3bd  /tmp/aiops-136-r1/before/sim/simkit/net/sites.py
d4bce09da67391f35ef917f5026c85e45d982fe1ec0ed0841d4c1dc0712cf3bd  -
fcead09c82e9e9feaf6b543d8143d33e6dc27b3d45c460765a6ebb5cca05a872  sim/tests/unit/net/netfix.py
fcead09c82e9e9feaf6b543d8143d33e6dc27b3d45c460765a6ebb5cca05a872  /tmp/aiops-136-r1/before/sim/tests/unit/net/netfix.py
f116f2c914048f9586672f07ce463697681e552ed912a53d00a9ef45c81059e0  sim/tests/unit/net/test_checks_graph.py
f116f2c914048f9586672f07ce463697681e552ed912a53d00a9ef45c81059e0  /tmp/aiops-136-r1/before/sim/tests/unit/net/test_checks_graph.py
f9d12bd2619c89ea5d25f6dea20bf5b9f8f15338bbc3b16e9da8ff5f5e3850f3  sim/tests/unit/net/test_sites.py
f9d12bd2619c89ea5d25f6dea20bf5b9f8f15338bbc3b16e9da8ff5f5e3850f3  /tmp/aiops-136-r1/before/sim/tests/unit/net/test_sites.py
87ff48e2629f9c549b38a16b0d71ead990f728ca5e3a81a0d73593f9fd29e919  -
87ff48e2629f9c549b38a16b0d71ead990f728ca5e3a81a0d73593f9fd29e919  -
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 1** · 2026-12-31 16:27:21 UTC · 11 s · commit `22eac3791c4b` · code `9139f411a1d2` · 675 lines, the last 60 shown · SHA-256 `b0a503895189d8636b2dc027a59e47c72e4282e09df4db0c61b10fe60576d571`

```
$ cd /tmp/aiops-136-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/net
                break
            rev = g.reverse_of(cur)
            nxt = [x for x in g.out_edges.get(cur.to_node, []) if (rev is None or x != rev.id) and x not in chain
                   and any(w in g.edges[x].osm_ways for w in wanted[pos:])]
            if not nxt:
                break
            if len(nxt) > 1:
                raise _fail(site, spec.id, f"the walk branches after edge {cur.id}: {sorted(nxt)}")
            chain.append(nxt[0])
        covered = set().union(*(g.edges[x].osm_ways for x in chain))
        gaps = [w for w in ways if w not in covered]
        if gaps:
            raise _fail(site, spec.id, f"the ways do not form one continuous road: {gaps} not reached from way {first}")
        if ways[-1] not in g.edges[chain[-1]].osm_ways:
            raise _fail(site, spec.id, f"the walk ends on edge {chain[-1]}, not on the last way {ways[-1]}")
        if spec.end_node is not None:
            gate_node = spec.end_node
        else:
            last_way = way_xy[ways[-1]]
            fwd = _forward(g, last_way, g.edges[chain[-1]])
            gate_node = last_way[-1][0] if fwd else last_way[0][0]
        if g.edges[chain[-1]].to_node != gate_node:
            what = f"end_node {gate_node}" if spec.end_node else f"the gate node {gate_node} (the end of way {ways[-1]})"
>           raise _fail(site, spec.id, f"{what} is not a junction where the walk ends (merged, joined, or not on these "
                                       f"ways); the walk ends at junction {g.edges[chain[-1]].to_node}")
E           simkit.errors.InvalidInput: site hand-site, gate approach ring.a1: the gate node 503 (the end of way 50) is not a junction where the walk ends (merged, joined, or not on these ways); the walk ends at junction 502 (R6.3)

sim/simkit/net/sites.py:154: InvalidInput
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[stem-and-loop-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[stem-and-loop-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[one-way-ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[one-way-ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[stem-and-loop-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[stem-and-loop-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[one-way-ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[one-way-ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_connections_pass_where_each_piece_of_a_ring_leads_to_the_next[ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_connections_pass_where_each_piece_of_a_ring_leads_to_the_next[ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_connections_pass_where_each_piece_of_a_ring_leads_to_the_next[stem-and-loop-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_connections_pass_where_each_piece_of_a_ring_leads_to_the_next[stem-and-loop-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_ring_edge_that_can_only_turn_back_is_flagged[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_ring_edge_that_can_only_turn_back_is_flagged[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_one_way_ring_is_no_two_way_dead_end[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_one_way_ring_is_no_two_way_dead_end[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_of_two_edges_over_the_same_points_the_negated_id_is_the_reverse[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_of_two_edges_over_the_same_points_the_negated_id_is_the_reverse[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_without_a_negated_id_the_first_by_id_is_the_reverse[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_without_a_negated_id_the_first_by_id_is_the_reverse[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_detour_back_is_not_the_reverse_of_a_straight_edge
FAILED sim/tests/unit/net/test_checks_graph.py::test_an_edge_is_never_its_own_reverse
FAILED sim/tests/unit/net/test_checks_graph.py::test_two_edges_round_one_loop_are_each_others_reverse_not_their_own[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_two_edges_round_one_loop_are_each_others_reverse_not_their_own[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_loader_keeps_what_the_reverse_needs
FAILED sim/tests/unit/net/test_sites.py::test_the_walk_follows_a_way_that_passes_a_junction_twice
30 failed, 130 passed in 1.57s
```
<!-- /evidence E2 -->

Ticket #136, C (criterion 6, the pins): six ids of three new tests pass on the code before the change, because today's rule answers them rightly: `test_the_stem_of_a_loop_still_ends_in_a_two_way_dead_end` and `test_a_plain_two_way_road_keeps_its_answers`, each in both orders, and `test_an_edge_without_a_shape_runs_straight_between_its_junctions[no-shape]` and `[empty-shape]`. The copy `/tmp/aiops-136-r1/m1/` is the tree as it ends with one place of the finished `graph.py` changed. E3: the one changed place: `reverse_of` compares a candidate's points with the edge's points in their own order, not in reverse order. E4: on that copy the net tests exit 1 with `34 failed, 126 passed`, and the `FAILED` lines name all six pin ids, among 28 other ids that need a reverse to be found.

<!-- evidence E3 -->
**E3: exit 1** · 2026-12-31 16:27:42 UTC · 0 s · commit `22eac3791c4b` · code `9139f411a1d2` · 4 lines · SHA-256 `21575613dd5d0161d6ebf4acbf52c51cb757ae6e2394b64c8fd6467781630d5b`

```
$ diff sim/simkit/net/checks/graph.py /tmp/aiops-136-r1/m1/sim/simkit/net/checks/graph.py
121c121
<                 back = self._points(e)[::-1]
---
>                 back = self._points(e)
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 1** · 2026-12-31 16:27:46 UTC · 11 s · commit `22eac3791c4b` · code `9139f411a1d2` · 796 lines, the last 60 shown · SHA-256 `9e469a65cf02b8bc7fc68997905f17a44fcfa4f97e00df3f4230813d8e13a47a`

```
$ cd /tmp/aiops-136-r1/m1 && bash sim/tools/host_checks.sh sim/tests/unit/net
        ("spec", "message"),
        [
            ({"osm_ways": ["1001", "9999"]}, r"OSM ways \['9999'\] are not in the network"),
            ({"osm_ways": ["1001", "1003"]}, "do not form one continuous road"),
            ({"detector_length_m": 5000}, "shorter than detector_length_m"),
            ({"lane_index": 5}, "has no lane index 5"),
            ({"osm_ways": ["1101"], "direction": "forward", "detector_length_m": 50}, None),  # resolves: a control
        ],
    )
    def test_bad_approaches_fail_naming_site_and_approach(spec, message):
        if message is None:
            resolve(**spec)
            return
        with pytest.raises(InvalidInput) as exc:
            resolve(**spec)
        assert "site fixture-site, gate approach west.a1" in str(exc.value)
>       assert re.search(message, str(exc.value))
E       assert None
E        +  where None = <function search at 0x7ca0a10dea20>('has no lane index 5', "site fixture-site, gate approach west.a1: the walk branches after edge 1001: ['-1001', '1002'] (R6.3)")
E        +    where <function search at 0x7ca0a10dea20> = re.search
E        +    and   "site fixture-site, gate approach west.a1: the walk branches after edge 1001: ['-1001', '1002'] (R6.3)" = str(InvalidInput("site fixture-site, gate approach west.a1: the walk branches after edge 1001: ['-1001', '1002'] (R6.3)"))
E        +      where InvalidInput("site fixture-site, gate approach west.a1: the walk branches after edge 1001: ['-1001', '1002'] (R6.3)") = <ExceptionInfo InvalidInput("site fixture-site, gate approach west.a1: the walk branches after edge 1001: ['-1001', '1002'] (R6.3)") tblen=3>.value

sim/tests/unit/net/test_sites.py:84: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_checks_graph.py::test_each_fixture_fails_exactly_its_check[dead_end-failing2]
FAILED sim/tests/unit/net/test_checks_graph.py::test_each_fixture_fails_exactly_its_check[no_connection-failing3]
FAILED sim/tests/unit/net/test_checks_graph.py::test_dead_ends_outside_the_district_are_exempt_and_counted
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_dead_end_offender_is_the_spur
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_connection_offender_is_the_restricted_street
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[stem-and-loop-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_reverse_is_the_same_piece_driven_the_other_way[stem-and-loop-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[ring-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[ring-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[stem-and-loop-file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_successors_leave_out_only_the_true_reverse[stem-and-loop-reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_ring_edge_that_can_only_turn_back_is_flagged[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_ring_edge_that_can_only_turn_back_is_flagged[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_stem_of_a_loop_still_ends_in_a_two_way_dead_end[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_stem_of_a_loop_still_ends_in_a_two_way_dead_end[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_plain_two_way_road_keeps_its_answers[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_a_plain_two_way_road_keeps_its_answers[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_of_two_edges_over_the_same_points_the_negated_id_is_the_reverse[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_of_two_edges_over_the_same_points_the_negated_id_is_the_reverse[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_without_a_negated_id_the_first_by_id_is_the_reverse[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_without_a_negated_id_the_first_by_id_is_the_reverse[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_an_edge_without_a_shape_runs_straight_between_its_junctions[no-shape]
FAILED sim/tests/unit/net/test_checks_graph.py::test_an_edge_without_a_shape_runs_straight_between_its_junctions[empty-shape]
FAILED sim/tests/unit/net/test_checks_graph.py::test_two_edges_round_one_loop_are_each_others_reverse_not_their_own[file-order]
FAILED sim/tests/unit/net/test_checks_graph.py::test_two_edges_round_one_loop_are_each_others_reverse_not_their_own[reversed]
FAILED sim/tests/unit/net/test_checks_graph.py::test_the_loader_keeps_what_the_reverse_needs
FAILED sim/tests/unit/net/test_checks_graph.py::test_scope_all_fails_other_two_way_dead_ends
FAILED sim/tests/unit/net/test_sites.py::test_the_gate_resolves_to_a_kerb_lane_sequence_ending_at_the_gate
FAILED sim/tests/unit/net/test_sites.py::test_lane_index_overrides_the_kerb_lane
FAILED sim/tests/unit/net/test_sites.py::test_end_node_must_be_on_the_walk - ...
FAILED sim/tests/unit/net/test_sites.py::test_bad_approaches_fail_naming_site_and_approach[spec2-shorter than detector_length_m]
FAILED sim/tests/unit/net/test_sites.py::test_bad_approaches_fail_naming_site_and_approach[spec3-has no lane index 5]
34 failed, 126 passed in 1.57s
```
<!-- /evidence E4 -->

Ticket #136, D: the finished tree. E5: CI's three host steps (install, ruff, the tests that are not golden) exit 0. E6: CI's golden step exits 0 in an image that the same command builds from this code; it holds M3's build test, which runs the checks on the networks that netconvert writes in the image. E7: `git status --porcelain` lists five changed files and this evidence file, each of them a file that criterion 13 allows.

<!-- evidence E5 -->
**E5: exit 0** · 2026-12-31 16:30:55 UTC · 68 s · commit `22eac3791c4b` · code `9139f411a1d2` · 22 lines, the last 20 shown · SHA-256 `a1c7421adb6e4b228558d577729395883adb0e90928107731d689b6d81ed8521`

```
$ bash sim/tools/host_checks.sh
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 18%]
........................................................................ [ 24%]
........................................................................ [ 30%]
........................................................................ [ 36%]
........................................................................ [ 42%]
........................................................................ [ 48%]
........................................................................ [ 54%]
........................................................................ [ 60%]
........................................................................ [ 66%]
........................................................................ [ 72%]
........................................................................ [ 78%]
........................................................................ [ 84%]
........................................................................ [ 90%]
........................................................................ [ 96%]
....................................                                     [100%]
1188 passed, 126 deselected in 60.21s (0:01:00)
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 0** · 2026-12-31 16:32:08 UTC · 145 s · commit `22eac3791c4b` · code `9139f411a1d2` · image `simkit:dev d76270a5b482` built · 35 lines, the last 20 shown · SHA-256 `38279801ae3acb6799003f2b925799cdd19e0c5d76a8a07a941d739f69509f0f`

```
$ docker build -q -t simkit:dev sim && docker run --memory 8g --rm simkit:dev pytest -m golden
.......                                    [ 20%]
tests/golden/test_m2_flows.py .......................................... [ 53%]
...................................                                      [ 81%]
tests/golden/test_m5b.py ....
[m5b golden] baseline=False 22:05-22:10 mean speed (m/s), dry -> storm: CG 13.11 -> 6.40, CN 13.13 -> 6.21, CS 12.73 -> 6.38, CW 12.11 -> 5.73, SC 9.82 -> 5.11, WC 9.44 -> 5.17

[m5b golden] baseline=True 22:05-22:10 mean speed (m/s), dry -> storm: CN 13.11 -> 6.20, CS 12.70 -> 6.38, CW 12.09 -> 5.73, SC 9.81 -> 5.11, WC 9.46 -> 5.26
.
[m5b golden] dry baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20

[m5b golden] dry baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20

[m5b golden] golden-storm-v0 baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20

[m5b golden] golden-storm-v0 baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
...                                        [ 88%]
tests/golden/test_m5b_defaults.py ..                                     [ 89%]
tests/golden/test_m5b_sumo.py .............                              [100%]

=============== 126 passed, 1188 deselected in 143.38s (0:02:23) ===============
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 0** · 2026-12-31 16:34:44 UTC · 0 s · commit `22eac3791c4b` · code `9139f411a1d2` · 6 lines · SHA-256 `ee7ecf11d1748f13c5615cce1531eed7172ee15cb9f05450ab4503846bbe111e`

```
$ git status --porcelain
 M .kiro/specs/m3-network-build/design.md
 M sim/simkit/net/checks/graph.py
 M sim/tests/unit/net/netfix.py
 M sim/tests/unit/net/test_checks_graph.py
 M sim/tests/unit/net/test_sites.py
?? docs/60-evidence/aiops-136.md
```
<!-- /evidence E7 -->
