# Lane closures, one file per site (M5b design §3.6, §9; D9)

No site has a closure file yet: the golden site is still open (CLAUDE.md; OQ-1). A file is `<site>.yaml`:

```yaml
id: <site>
approval: {by: null, date: null}
sources: []
closures:
  - {id: kerb-lane-gate-north, approaches: [north.a1], source: assumption}
```

An enabled closure closes the kerb lane (`<edge>_0`) of every edge of each named gate approach, for the whole run,
to every vehicle class except the study's fleets' classes (OQ-12). A closure on a one-lane edge is refused.

The closure `golden-gate-lane`, which M4's redrive and Spot checks enable, must stay undefined: those checks rely on
it exiting 2 (M4 design §13 step 6).
