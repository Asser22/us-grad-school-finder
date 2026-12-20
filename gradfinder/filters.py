"""Pure filters over the school records. No network, so they are easy to test."""

from __future__ import annotations

import csv
from typing import Iterable

# CIP codes (2020 edition, 4 digits) for computing fields. The Scorecard
# reports programs at this level, so "Artificial Intelligence" (11.0102) is
# counted inside 11.01 rather than on its own.
CS_CIP_PREFIXES = (
    "11",    # Computer and Information Sciences, every subfield
    "1409",  # Computer Engineering
    "3008",  # Mathematics and Computer Science
    "3030",  # Computational Science
    "3070",  # Data Science
    "3071",  # Data Analytics
)
MASTERS, DOCTORAL = 5, 6


def graduate_cs_programs(programs: Iterable[dict], levels: set[int] = frozenset({MASTERS, DOCTORAL})) -> list[dict]:
    """Keep computing programs offered at the given degree levels (master's and PhD by default)."""
    return [p for p in programs if str(p.get("code", "")).startswith(CS_CIP_PREFIXES) and p.get("level") in levels]


def has_cs(school: dict, min_share: float = 0.0) -> bool:
    """True if more than `min_share` of the school's degrees are in computer science."""
    share = school.get("computer_program_percentage")
    return share is not None and float(share) > min_share


def load_gre_policies(path: str) -> dict[str, str]:
    """Read a CSV with columns name,gre into {name: 'required' | 'optional' | 'not accepted'}."""
    with open(path, newline="", encoding="utf-8") as f:
        return {row["name"].strip(): row["gre"].strip().lower() for row in csv.DictReader(f)}


def gre_not_required(school: dict, policies: dict[str, str]) -> bool:
    """Schools you have checked and found GRE optional or not accepted. Unchecked ones are dropped."""
    return policies.get(school["name"]) in {"optional", "not required", "not accepted", "no"}


def apply(
    schools: Iterable[dict],
    *,
    min_cs_share: float = 0.0,
    states: set[str] | None = None,
    max_tuition: float | None = None,
    ownership: set[str] | None = None,
    exclude_single_gender: bool = True,
    gre_policies: dict[str, str] | None = None,
) -> list[dict]:
    """Run every filter the user asked for and return what is left."""
    out = []
    for s in schools:
        if not has_cs(s, min_cs_share):
            continue
        if exclude_single_gender and (s.get("men_only") or s.get("women_only")):
            continue
        if states and s.get("state") not in states:
            continue
        if ownership and s.get("ownership") not in ownership:
            continue
        if max_tuition is not None:
            tuition = s.get("out_of_state_tuition")
            if tuition is None or tuition > max_tuition:
                continue
        if gre_policies is not None and not gre_not_required(s, gre_policies):
            continue
        out.append(s)
    return out
