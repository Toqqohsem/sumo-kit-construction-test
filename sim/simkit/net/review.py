"""Gate-area review pack (M3 design §8; R7.1, R7.3; OQ-9).

`simkit net review-pack` writes a network cropped around one site's gates, for Ahmad's netedit review,
and a prefilled checklist. It never writes or approves the review record: only Ahmad does (R7.2, R7.3).
"""

import argparse
import gzip
import json
import shutil
import subprocess
from pathlib import Path

from simkit.errors import InvalidInput, MissingInput, ToolFailed
from simkit.models import GateApproach, NetworkManifest
from simkit.net.checks.graph import load
from simkit.net.osm import sha256_file

CHECKLIST_ITEMS = [  # FS › Pre-mortem failure modes, plus this project's left-hand rule and detectors
    "Turn lanes on each approach match the road",
    "One-way directions are right",
    "Junctions merged by --junctions.join are right (no road wrongly joined or split)",
    "Lane counts and widths match the road",
    "Signal positions and phases are plausible",
    "No signal sits on an approach node short of its intersection while the intersection itself has none "
    "(OSM often tags signals that way; OQ-12)",
    "Junctions on the crop's edge lost roads and netconvert recomputed their logic and signals: judge those "
    "junctions in the bundle's network, not in the crop",
    "The gate connects into the site from the right lanes",
    "Traffic drives on the left everywhere in the crop",
    "Each gate detector covers the right lanes and length",
]


def _gates(bundle: Path, site: str) -> tuple[NetworkManifest, list[GateApproach]]:
    try:
        manifest = NetworkManifest.model_validate_json((bundle / "manifest.json").read_bytes())
    except FileNotFoundError as exc:
        raise MissingInput(f"{bundle}/manifest.json not found") from exc
    if site not in manifest.sites:
        raise InvalidInput(f"site {site!r} is not in network {manifest.region}/{manifest.version}: {manifest.sites}")
    try:
        raw = json.loads((bundle / "sites" / site / "gates.json").read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise MissingInput(f"{bundle}/sites/{site}/gates.json not found") from exc
    return manifest, [GateApproach.model_validate(g) for g in raw]


def boundary(bundle: Path, manifest: NetworkManifest, gates: list[GateApproach], radius_m: float) -> list[float]:
    """[xmin, ymin, xmax, ymax] in network coordinates: the gates' edges' junctions, widened by the radius."""
    g = load(bundle / manifest.net_file)
    xs, ys = [], []
    for gate in gates:
        for lane in gate.lanes:
            edge = g.edges.get(lane.rsplit("_", 1)[0])
            if edge is None:
                raise InvalidInput(f"gate {gate.id}: lane {lane} is not in the network")
            for jid in (edge.from_node, edge.to_node):
                j = g.junctions[jid]
                xs.append(j.x)
                ys.append(j.y)
    return [min(xs) - radius_m, min(ys) - radius_m, max(xs) + radius_m, max(ys) + radius_m]


def write_pack(bundle: Path, site: str, radius_m: float, out: Path) -> Path:
    if not radius_m > 0:
        raise InvalidInput(f"--radius-m must be positive, not {radius_m} (OQ-9: no default)")
    manifest, gates = _gates(bundle, site)
    box = boundary(bundle, manifest, gates, radius_m)
    out.mkdir(parents=True, exist_ok=True)
    net_plain = out / "bundle.net.xml"
    with gzip.open(bundle / manifest.net_file, "rb") as src, open(net_plain, "wb") as dst:
        shutil.copyfileobj(src, dst, 1 << 20)
    review_net = out / "review.net.xml"
    cmd = ["netconvert", "-s", str(net_plain), "--keep-edges.in-boundary", ",".join(f"{v:.2f}" for v in box),
           "-o", str(review_net)]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    except OSError as exc:
        raise MissingInput(f"netconvert is not runnable: {exc}") from exc
    if done.returncode != 0:
        raise ToolFailed("netconvert crop failed: " + " | ".join(done.stderr.strip().splitlines()[-5:]))
    net_plain.unlink()

    manifest_hash = sha256_file(bundle / "manifest.json")
    lines = [
        f"# Gate-area review: site `{site}`, network `{manifest.region}/{manifest.version}`",
        "",
        "Prepared by `simkit net review-pack`. Open `review.net.xml` in netedit and go through each item.",
        f"Record the outcome yourself in `scenarios/sites/{site}/review-{manifest.version}.md` (M3 R7.2).",
        "Agents never write or approve that file (R7.3).",
        "",
        f"- Network manifest SHA-256: `{manifest_hash}`",
        f"- Crop: {radius_m} m around the gates' edges, network box {[round(v, 2) for v in box]}",
        "",
        "## Gate approaches",
        "",
    ]
    for gate in gates:
        lines.append(f"- `{gate.id}` (gate `{gate.gate}`): lanes {', '.join(f'`{x}`' for x in gate.lanes)}; "
                     f"detector from {gate.pos} m on the first lane to {gate.end_pos} m on the last")
    lines += ["", "## Checklist", ""]
    lines += [f"- [ ] {item}" for item in CHECKLIST_ITEMS]
    lines += ["", "Reviewer: ", "Date: ", "Outcome: ", ""]
    (out / "checklist.md").write_text("\n".join(lines), encoding="utf-8")
    return out


def cmd_review_pack(args: argparse.Namespace) -> int:
    out = write_pack(Path(args.bundle), args.site, args.radius_m, Path(args.out))
    print(json.dumps({"event": "review_pack_written", "out": str(out), "site": args.site}))
    return 0


def add_parser(nsub) -> None:
    p = nsub.add_parser("review-pack", help="a cropped network and checklist for a site's gate-area review (R7)")
    p.add_argument("--bundle", required=True, help="the bundle folder inputs/net/<region>/<version>/")
    p.add_argument("--site", required=True)
    p.add_argument("--radius-m", type=float, required=True, help="crop radius around the gates (OQ-9: no default)")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_review_pack)
