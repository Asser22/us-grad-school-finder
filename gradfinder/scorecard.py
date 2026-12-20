"""Fetch US universities from the College Scorecard API.

The College Scorecard is the U.S. Department of Education's open dataset on
every degree-granting institution. A free key comes from https://api.data.gov/signup/
and is read from the SCORECARD_API_KEY environment variable.
"""

from __future__ import annotations

import os
import time
from typing import Iterator

import requests

BASE_URL = "https://api.data.gov/ed/collegescorecard/v1/schools"

OWNERSHIP = {1: "Public", 2: "Private Non-Profit", 3: "Private For-Profit"}

FIELDS = [
    "id",
    "school.name",
    "school.city",
    "school.state",
    "school.school_url",
    "school.ownership",
    "school.men_only",
    "school.women_only",
    "latest.admissions.admission_rate.overall",
    "latest.cost.tuition.in_state",
    "latest.cost.tuition.out_of_state",
    "latest.student.size",
    "latest.academics.program_percentage.computer",
]


def api_key() -> str:
    key = os.environ.get("SCORECARD_API_KEY")
    if not key:
        raise SystemExit("Set SCORECARD_API_KEY. Get a free key at https://api.data.gov/signup/")
    return key


def to_school(raw: dict) -> dict:
    """Flatten one API record into the shape every other command uses."""
    return {
        "id": raw.get("id"),
        "name": raw.get("school.name"),
        "city": raw.get("school.city"),
        "state": raw.get("school.state"),
        "url": raw.get("school.school_url") or "",
        "ownership": OWNERSHIP.get(raw.get("school.ownership"), "Unknown"),
        "men_only": raw.get("school.men_only") == 1,
        "women_only": raw.get("school.women_only") == 1,
        "admission_rate": raw.get("latest.admissions.admission_rate.overall"),
        "in_state_tuition": raw.get("latest.cost.tuition.in_state"),
        "out_of_state_tuition": raw.get("latest.cost.tuition.out_of_state"),
        "student_size": raw.get("latest.student.size"),
        "computer_program_percentage": raw.get("latest.academics.program_percentage.computer"),
    }


def fetch_graduate_schools(key: str, per_page: int = 100, pause: float = 0.5) -> Iterator[dict]:
    """Yield every school whose highest degree is a graduate degree, page by page."""
    page = 0
    while True:
        params = {
            "api_key": key,
            "page": page,
            "per_page": per_page,
            # 4 = graduate degree, the highest level the Scorecard records
            "school.degrees_awarded.highest__range": "4..",
            "fields": ",".join(FIELDS),
        }
        resp = requests.get(BASE_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        for raw in data["results"]:
            yield to_school(raw)
        if (page + 1) * per_page >= data["metadata"]["total"]:
            return
        page += 1
        time.sleep(pause)


def fetch_programs(key: str, school_id: int) -> list[dict]:
    """Return the school's programs by 4-digit CIP code, with the degree level of each.

    Levels follow the Scorecard: 3 bachelor's, 5 master's, 6 doctoral,
    7 first professional, 8 graduate certificate.
    """
    params = {"api_key": key, "id": school_id, "fields": "latest.programs.cip_4_digit"}
    resp = requests.get(BASE_URL, params=params, timeout=30)
    resp.raise_for_status()
    results = resp.json().get("results") or [{}]
    programs = results[0].get("latest.programs.cip_4_digit") or []
    return [
        {
            "code": p.get("code", ""),
            "title": (p.get("title") or "").rstrip("."),
            "level": (p.get("credential") or {}).get("level"),
            "degree": (p.get("credential") or {}).get("title"),
        }
        for p in programs
    ]
