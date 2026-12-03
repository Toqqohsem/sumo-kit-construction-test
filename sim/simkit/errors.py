"""Failure classes and their exit codes (design §11; R9.1).

0 completed (valid or invalid) - 1 bug - 2 invalid input - 3 missing input - 4 SUMO error -
5 inconsistent output - 6 store write failed - 143 terminated by signal.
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


class SumoFailed(SimkitError):
    exit_code = 4
    error_class = "sumo_error"


class InconsistentOutput(SimkitError):
    exit_code = 5
    error_class = "inconsistent_output"


class StoreWriteFailed(SimkitError):
    exit_code = 6
    error_class = "store_write_failed"


class Terminated(SimkitError):
    exit_code = 143
    error_class = "terminated"
