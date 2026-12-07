"""simkit.scenario: personas, deliveries, conditions and closures (module M5b).

This file imports nothing on purpose. The Lambda images import the light modules (models, library, transfer,
schedule, ban) with pyarrow, sumolib and TraCI absent (M5b design §2; M4 OQ-1), so no import here may pull in the
heavy ones (defaults, netread, personas, deliveries, conditions, closures, check).
"""
