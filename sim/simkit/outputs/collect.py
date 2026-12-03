"""Read a run's SUMO outputs into the fixed-schema tables (design §1 step 6).

XML is the default path; the direct-Parquet path is used only where the golden test proved the two
normalise to identical tables (D9). The statistic output and the SSM output are always XML.
"""

from pathlib import Path

import pyarrow as pa

from simkit.errors import InconsistentOutput
from simkit.outputs import parquet_readers, xml_readers
from simkit.outputs.normalize import normalize
from simkit.outputs.schemas import TABLES


def _need(path: Path) -> Path:
    if not path.is_file():
        raise InconsistentOutput(f"expected SUMO output missing: {path.name}")
    return path


def collect(outputs: dict[str, Path], output_path: str, variant_id: str, decimals: int,
            detector_gate: dict[str, str]) -> dict[str, pa.Table]:
    reader = xml_readers if output_path == "xml" else parquet_readers
    tables = {
        "tripinfo": normalize(TABLES["tripinfo"], reader.tripinfo(_need(outputs["tripinfo"])), variant_id, decimals),
        "edgedata": normalize(TABLES["edgedata"], reader.edgedata(_need(outputs["edgedata"])), variant_id, decimals),
        "gate_queue": normalize(TABLES["gate_queue"], reader.lane_area(_need(outputs["gate_queue"])), variant_id,
                                decimals, detector_gate),
        "stats": normalize(TABLES["stats"], [xml_readers.statistics(_need(outputs["stats"]))], variant_id, decimals),
    }
    if "conflicts" in outputs:
        tables["conflicts"] = normalize(TABLES["conflicts"], xml_readers.ssm_conflicts(_need(outputs["conflicts"])),
                                        variant_id, decimals)
    return tables
