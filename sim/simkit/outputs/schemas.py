"""The five results tables: the single source for scenarios/schema/tables/ (design §7; R5.2, R5.3).

Types use the names in M1's Glue-table contract (M1 design §6): string, int64, int32, float64,
float32, bool. study_id is the partition key, taken from the S3 key path, never a column.
Column names are SUMO's attribute in snake_case; an Athena reserved word is renamed (left ->
left_veh; a conflict's begin/end -> conflict_begin/conflict_end).

The column lists were written from SUMO's documentation, then fixed against real 1.28.0 output
in task 6 (differences recorded in docs/50-implementations/m2-sim-container.md).
"""

from dataclasses import asdict, dataclass, field
from typing import Literal

ColumnType = Literal["string", "int64", "int32", "float64", "float32", "bool"]
TYPES: tuple[str, ...] = ("string", "int64", "int32", "float64", "float32", "bool")


@dataclass(frozen=True)
class Column:
    name: str
    type: ColumnType
    unit: str | None = None
    sumo: str | None = None  # SUMO element.attribute (or attribute) it comes from; None = derived
    nullable: bool = True
    sentinel: int | None = None  # SUMO's "no value" marker, mapped to null (D7)
    doc: str = ""


@dataclass(frozen=True)
class TableSchema:
    table: str
    sort_key: tuple[str, ...]
    columns: tuple[Column, ...]
    doc: str = ""
    schema_version: int = 1
    partition_keys: tuple[dict[str, str], ...] = field(default=({"name": "study_id", "type": "string"},))

    @property
    def names(self) -> list[str]:
        return [c.name for c in self.columns]

    def column(self, name: str) -> Column:
        for c in self.columns:
            if c.name == name:
                return c
        raise KeyError(name)

    def to_json(self) -> dict:
        d = asdict(self)
        d["sort_key"] = list(self.sort_key)
        d["partition_keys"] = list(self.partition_keys)
        d["columns"] = [{k: v for k, v in asdict(c).items()} for c in self.columns]
        return {
            "table": d["table"],
            "schema_version": d["schema_version"],
            "doc": d["doc"],
            "partition_keys": d["partition_keys"],
            "sort_key": d["sort_key"],
            "columns": d["columns"],
        }


def _c(name, type_, unit=None, sumo=None, nullable=True, sentinel=None, doc=""):
    return Column(name, type_, unit, sumo, nullable, sentinel, doc)


VARIANT = _c("variant_id", "string", nullable=False, doc="12-hex variant id (design §4.4)")
T = "SUMO seconds since 00:00 MYT (design §5)"
NO_TRAFFIC = "Null in an interval with no traffic on the edge (SUMO 1.28.0 omits the attribute; task 6)"
NO_VEH = "Null in an interval with no vehicle (SUMO 1.28.0 writes -1; task 6)"

TRIPINFO = TableSchema(
    table="tripinfo",
    doc="One row per vehicle that departed (and, with write-unfinished, per vehicle still running "
    "at the end). Raw SUMO units.",
    sort_key=("vehicle_id",),
    columns=(
        VARIANT,
        _c("vehicle_id", "string", sumo="id", nullable=False),
        _c("vtype", "string", sumo="vType"),
        _c("depart", "float64", "s", "depart", doc=f"Departure time, {T}"),
        _c("depart_lane", "string", sumo="departLane"),
        _c("depart_pos", "float64", "m", "departPos"),
        _c("depart_speed", "float64", "m/s", "departSpeed"),
        _c("depart_delay", "float64", "s", "departDelay"),
        _c("arrival", "float64", "s", "arrival", sentinel=-1, doc=f"Arrival time, {T}; null if unfinished"),
        _c("arrival_lane", "string", sumo="arrivalLane"),
        _c("arrival_pos", "float64", "m", "arrivalPos", sentinel=-1),
        _c("arrival_speed", "float64", "m/s", "arrivalSpeed", sentinel=-1),
        _c("duration", "float64", "s", "duration"),
        _c("route_length", "float64", "m", "routeLength"),
        _c("waiting_time", "float64", "s", "waitingTime"),
        _c("waiting_count", "int64", "count", "waitingCount"),
        _c("stop_time", "float64", "s", "stopTime"),
        _c("time_loss", "float64", "s", "timeLoss"),
        _c("reroute_no", "int64", "count", "rerouteNo"),
        _c("devices", "string", sumo="devices"),
        _c("speed_factor", "float64", "ratio", "speedFactor"),
        _c("vaporized", "string", sumo="vaporized"),
        _c("finished", "bool", sumo=None, nullable=False, doc="Derived: the vehicle arrived before the end (D7)"),
    ),
)

EDGEDATA = TableSchema(
    table="edgedata",
    doc="One row per edge per interval (edgeData). SUMO 1.28.0 bug #18524: entered/left_veh over-count "
    "vehicles that teleport across an edge; do not build KPIs on them until the pin moves.",
    sort_key=("interval_begin", "edge_id"),
    columns=(
        VARIANT,
        _c("interval_id", "string", sumo="interval.id"),
        _c("interval_begin", "float64", "s", "interval.begin", nullable=False, doc=T),
        _c("interval_end", "float64", "s", "interval.end", nullable=False, doc=T),
        _c("edge_id", "string", sumo="edge.id", nullable=False),
        _c("sampled_seconds", "float64", "s", "sampledSeconds", nullable=False),
        _c("traveltime", "float64", "s", "traveltime", doc=NO_TRAFFIC),
        _c("overlap_traveltime", "float64", "s", "overlapTraveltime", doc=NO_TRAFFIC),
        _c("density", "float64", "veh/km", "density", doc=NO_TRAFFIC),
        _c("lane_density", "float64", "veh/km", "laneDensity", doc=NO_TRAFFIC),
        _c("overlap_density", "float64", "veh/km", "overlapDensity", doc=NO_TRAFFIC),
        _c("occupancy", "float64", "%", "occupancy", doc=NO_TRAFFIC),
        _c("waiting_time", "float64", "s", "waitingTime", doc=NO_TRAFFIC),
        _c("time_loss", "float64", "s", "timeLoss", doc=NO_TRAFFIC),
        _c("speed", "float64", "m/s", "speed", doc=NO_TRAFFIC),
        _c("speed_relative", "float64", "ratio", "speedRelative", doc=NO_TRAFFIC),
        _c("flow", "float64", "veh/h", "flow", doc=NO_TRAFFIC),
        _c("distance", "float64", "m", "distance"),
        _c("departed", "int64", "count", "departed"),
        _c("arrived", "int64", "count", "arrived"),
        _c("entered", "int64", "count", "entered"),
        _c("left_veh", "int64", "count", "left"),
        _c("lane_changed_from", "int64", "count", "laneChangedFrom"),
        _c("lane_changed_to", "int64", "count", "laneChangedTo"),
        _c("teleported", "int64", "count", "teleported", nullable=False, doc="0 when SUMO omits it"),
        _c("vaporized", "int64", "count", "vaporized", nullable=False, doc="0 when SUMO omits it"),
    ),
)

GATE_QUEUE = TableSchema(
    table="gate_queue",
    doc="One row per gate-approach lane-area detector per interval.",
    sort_key=("detector_id", "interval_begin"),
    columns=(
        VARIANT,
        _c("detector_id", "string", sumo="interval.id", nullable=False),
        _c("gate", "string", sumo=None, doc="From gates.json"),
        _c("interval_begin", "float64", "s", "interval.begin", nullable=False, doc=T),
        _c("interval_end", "float64", "s", "interval.end", nullable=False, doc=T),
        _c("sampled_seconds", "float64", "s", "sampledSeconds"),
        _c("mean_time_loss", "float64", "s", "meanTimeLoss", sentinel=-1, doc=NO_VEH),
        _c("mean_halting_duration", "float64", "s", "meanHaltingDuration"),
        _c("max_halting_duration", "float64", "s", "maxHaltingDuration"),
        _c("halting_duration_sum", "float64", "s", "haltingDurationSum"),
        _c("mean_interval_halting_duration", "float64", "s", "meanIntervalHaltingDuration"),
        _c("max_interval_halting_duration", "float64", "s", "maxIntervalHaltingDuration"),
        _c("interval_halting_duration_sum", "float64", "s", "intervalHaltingDurationSum"),
        _c("mean_speed", "float64", "m/s", "meanSpeed", sentinel=-1, doc=NO_VEH),
        _c("mean_occupancy", "float64", "%", "meanOccupancy"),
        _c("max_occupancy", "float64", "%", "maxOccupancy"),
        _c("max_jam_length_in_meters", "float64", "m", "maxJamLengthInMeters"),
        _c("mean_max_jam_length_in_meters", "float64", "m", "meanMaxJamLengthInMeters"),
        _c("jam_length_in_meters_sum", "float64", "m", "jamLengthInMetersSum"),
        _c("max_jam_length_in_vehicles", "int64", "vehicles", "maxJamLengthInVehicles"),
        _c("jam_length_in_vehicles_sum", "int64", "vehicles", "jamLengthInVehiclesSum"),
        _c("mean_max_jam_length_in_vehicles", "float64", "vehicles", "meanMaxJamLengthInVehicles"),
        _c("mean_vehicle_number", "float64", "vehicles", "meanVehicleNumber"),
        _c("n_veh_entered", "int64", "count", "nVehEntered"),
        _c("n_veh_left", "int64", "count", "nVehLeft"),
        _c("n_veh_seen", "int64", "count", "nVehSeen"),
        _c("started_halts", "int64", "count", "startedHalts"),
        _c("max_vehicle_number", "int64", "count", "maxVehicleNumber"),
    ),
)

STATS = TableSchema(
    table="stats",
    doc="One row per run, from the statistic output. With write-unfinished on (OQ-5), trip_* averages "
    "include truncated trips. Wall-clock values go to the run record's timing block, never here.",
    sort_key=("variant_id",),
    columns=(
        VARIANT,
        _c("vehicles_loaded", "int64", "count", "vehicles.loaded", nullable=False),
        _c("vehicles_inserted", "int64", "count", "vehicles.inserted", nullable=False),
        _c("vehicles_running", "int64", "count", "vehicles.running", nullable=False),
        _c("vehicles_waiting", "int64", "count", "vehicles.waiting", nullable=False),
        _c("teleports_total", "int64", "count", "teleports.total", nullable=False),
        _c("teleports_jam", "int64", "count", "teleports.jam", nullable=False),
        _c("teleports_yield", "int64", "count", "teleports.yield", nullable=False),
        _c("teleports_wrong_lane", "int64", "count", "teleports.wrongLane", nullable=False),
        _c("collisions", "int64", "count", "safety.collisions", nullable=False),
        _c("emergency_stops", "int64", "count", "safety.emergencyStops", nullable=False),
        _c("emergency_braking", "int64", "count", "safety.emergencyBraking", nullable=False),
        _c("trip_count", "int64", "count", "vehicleTripStatistics.count"),
        _c("trip_route_length", "float64", "m", "vehicleTripStatistics.routeLength"),
        _c("trip_speed", "float64", "m/s", "vehicleTripStatistics.speed"),
        _c("trip_duration", "float64", "s", "vehicleTripStatistics.duration"),
        _c("trip_waiting_time", "float64", "s", "vehicleTripStatistics.waitingTime"),
        _c("trip_time_loss", "float64", "s", "vehicleTripStatistics.timeLoss"),
        _c("trip_depart_delay", "float64", "s", "vehicleTripStatistics.departDelay"),
        _c("trip_depart_delay_waiting", "float64", "s", "vehicleTripStatistics.departDelayWaiting"),
        _c("trip_total_travel_time", "float64", "s", "vehicleTripStatistics.totalTravelTime"),
        _c("trip_total_depart_delay", "float64", "s", "vehicleTripStatistics.totalDepartDelay"),
        _c("sim_begin", "float64", "s", "performance.begin", doc=T),
        _c("sim_end", "float64", "s", "performance.end", doc=T),
    ),
)

CONFLICTS = TableSchema(
    table="conflicts",
    doc="One row per SSM conflict (only when the SSM device is on; OQ-16). Values are never asserted "
    "by the golden test, only the schema and the row count.",
    sort_key=("conflict_begin", "ego_id", "foe_id"),
    columns=(
        VARIANT,
        _c("ego_id", "string", sumo="conflict.ego", nullable=False),
        _c("foe_id", "string", sumo="conflict.foe", nullable=False),
        _c("conflict_begin", "float64", "s", "conflict.begin", nullable=False, doc=T),
        _c("conflict_end", "float64", "s", "conflict.end", nullable=False, doc=T),
        _c("min_ttc_s", "float64", "s", "minTTC.value", doc="Null where SUMO writes NA (not computed; task 6)"),
        _c("min_ttc_time", "float64", "s", "minTTC.time", doc=T),
        _c("max_drac_mps2", "float64", "m/s^2", "maxDRAC.value"),
        _c("max_drac_time", "float64", "s", "maxDRAC.time", doc=T),
        _c("pet_s", "float64", "s", "PET.value", doc="Null where SUMO writes NA (not computed; task 6)"),
        _c("pet_time", "float64", "s", "PET.time", doc=T),
    ),
)

TABLES: dict[str, TableSchema] = {t.table: t for t in (TRIPINFO, EDGEDATA, GATE_QUEUE, STATS, CONFLICTS)}
SESSION_TABLES: tuple[str, ...] = ("tripinfo", "edgedata", "gate_queue", "stats")
