"""simkit.pop: the synthetic population generator (module M5a).

Households and persons from published DOSM tables; trips only from a trip model Ahmad approved (M5a D5).
Every draw comes from simkit.rng.for_purpose; nothing here needs SUMO or network access (M5a R6.1).
"""

AGE_BANDS = ("0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
             "60-64", "65-69", "70-74", "75-79", "80-84", "85+")
WORKING_AGE_BANDS = AGE_BANDS[3:13]  # 15-19 .. 60-64: the Labour Force Survey's 15-64 (M5a D9)
SEXES = ("female", "male")  # sorted, the order every draw uses (design §6)
LABOUR_STATUSES = ("employed", "unemployed", "outside")  # the fixed order for largest-remainder ties (design §6)
