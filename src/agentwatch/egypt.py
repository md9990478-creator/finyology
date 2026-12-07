"""Egyptian facts used to make the synthetic data look realistic.

Each value says where it comes from. "Assumption" means we chose it for the demo; it is not a sourced fact
and must not be presented as one.
"""

from __future__ import annotations

# Birth-governorate codes in the 14-digit national ID (digits 8-9).
# Source: research answer 2 (docs/research/2026-12-03-agent-kyc-answer-2.md), citing a Bibliotheca
# Alexandrina guide checked against CAPMAS coding. Not checked against a Civil Status specification.
# The two numbers after each name are assumptions for the demo: a weight for how many agents a
# governorate gets, and the share of its outlets that are rural.
GOVERNORATES: dict[str, tuple[str, int, float]] = {
    "01": ("Cairo", 10, 0.0),
    "02": ("Alexandria", 6, 0.0),
    "03": ("Port Said", 1, 0.0),
    "04": ("Suez", 1, 0.0),
    "11": ("Damietta", 2, 0.6),
    "12": ("Dakahlia", 5, 0.7),
    "13": ("Sharqia", 5, 0.75),
    "14": ("Qalyubia", 4, 0.55),
    "15": ("Kafr El Sheikh", 3, 0.75),
    "16": ("Gharbia", 4, 0.7),
    "17": ("Menoufia", 3, 0.8),
    "18": ("Beheira", 4, 0.8),
    "19": ("Ismailia", 1, 0.55),
    "21": ("Giza", 7, 0.4),
    "22": ("Beni Suef", 3, 0.75),
    "23": ("Fayoum", 3, 0.8),
    "24": ("Minya", 4, 0.8),
    "25": ("Assiut", 4, 0.75),
    "26": ("Sohag", 4, 0.8),
    "27": ("Qena", 3, 0.8),
    "28": ("Aswan", 2, 0.6),
    "29": ("Luxor", 1, 0.6),
    "31": ("Red Sea", 1, 0.1),
    "32": ("New Valley", 1, 0.5),
    "33": ("Matrouh", 1, 0.4),
    "34": ("North Sinai", 1, 0.5),
    "35": ("South Sinai", 1, 0.3),
}
BORN_ABROAD = "88"  # same source: code 88 = born outside Egypt

# Working week: Sunday to Thursday, with Friday and Saturday off. Public holidays are ignored
# (assumption). Python's weekday(): Monday=0 ... Sunday=6.
WORKING_DAYS = {6, 0, 1, 2, 3}

# Opening hours by agent type. The post office hours follow one published example (08:00-15:00,
# research answer 2); the others are assumptions. Days use Python's weekday() numbers.
OPENING_HOURS: dict[str, tuple[set[int], str, str]] = {
    "post_office": ({6, 0, 1, 2, 3}, "08:00", "15:00"),
    "payment_outlet": ({5, 6, 0, 1, 2, 3}, "10:00", "22:00"),
    "mobile_shop": ({0, 1, 2, 3, 4, 5, 6}, "11:00", "23:00"),
    "mobile_unit": ({6, 0, 1, 2, 3}, "12:00", "21:00"),  # a post office's mobile unit, named in its contract
}
