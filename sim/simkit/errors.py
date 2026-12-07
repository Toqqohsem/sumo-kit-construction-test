"""Failure classes and their exit codes (design §11; R9.1).

0 completed (valid or invalid) - 1 bug - 2 invalid input - 3 input not readable (missing, access
denied, or unreadable after the store's retries) - 4 SUMO error - 5 inconsistent output - 6 store write
failed - 7 deadline reached (M4 R3.5) - 8 network checks failed (M3 R4.8, network build only) - 9 population
checks failed (M5a D12) - 143 terminated by signal.
"""


class SimkitError(Exception):
    exit_code = 1
    error_class = "bug"


class InvalidInput(SimkitError):
    exit_code = 2
    error_class = "invalid_input"


class Unsupported(InvalidInput):
    """A variant asks for a feature whose implementation is not installed (R3.8)."""

    error_class = "unsupported"


class MissingInput(SimkitError):
    exit_code = 3
    error_class = "missing_input"


class InputAccessDenied(SimkitError):
    """The store refused a read: a permission fault, not a missing input (M4 R3.3)."""

    exit_code = 3
    error_class = "access_denied"


class InputUnreadable(SimkitError):
    """A read still failed after the store's retries, for a reason other than missing or denied."""

    exit_code = 3
    error_class = "input_unreadable"


class SumoFailed(SimkitError):
    exit_code = 4
    error_class = "sumo_error"


class ToolFailed(SumoFailed):
    """netconvert, osmium or randomTrips.py failed (M3 design §10): exit 4, like a SUMO error."""

    error_class = "tool_error"


class InconsistentOutput(SimkitError):
    exit_code = 5
    error_class = "inconsistent_output"


class StoreWriteFailed(SimkitError):
    exit_code = 6
    error_class = "store_write_failed"


class DeadlineReached(SimkitError):
    """The run's deadline passed before SUMO exited (M4 R3.5). Retry helps: rarely."""

    exit_code = 7
    error_class = "deadline"


class NetworkChecksFailed(SimkitError):
    """`simkit net build`: an automated check failed, so no bundle was written (M3 R4.8)."""

    exit_code = 8
    error_class = "network_checks_failed"


class PopulationChecksFailed(SimkitError):
    """`simkit pop build`: a check that can fail did, so no bundle was written (M5a R5.5, D12)."""

    exit_code = 9
    error_class = "population_checks_failed"


class Terminated(SimkitError):
    exit_code = 143
    error_class = "terminated"
