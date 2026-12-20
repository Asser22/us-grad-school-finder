"""Command line: fetch, filter and list US graduate schools for CS and AI.

    python -m gradfinder fetch                     # all graduate schools -> schools.json
    python -m gradfinder filter --states CA,NY     # narrow them down -> shortlist.json
    python -m gradfinder programs shortlist.json   # keep schools with a CS/AI/data master's or PhD
    python -m gradfinder table shortlist.json      # print a numbered list, or --csv
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time

from . import filters, scorecard


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["schools"] if isinstance(data, dict) else data


def _save(schools: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(schools, f, indent=2)
    print(f"{len(schools)} schools written to {path}")


def cmd_fetch(a: argparse.Namespace) -> None:
    key = scorecard.api_key()
    schools = []
    for s in scorecard.fetch_graduate_schools(key):
        schools.append(s)
        if len(schools) % 500 == 0:
            print(f"  {len(schools)} so far")
    _save(schools, a.out)


def _csv_set(text: str | None) -> set[str] | None:
    return {t.strip() for t in text.split(",") if t.strip()} if text else None


def cmd_filter(a: argparse.Namespace) -> None:
    gre = filters.load_gre_policies(a.gre) if a.gre else None
    picked = filters.apply(
        _load(a.input),
        min_cs_share=a.min_cs_share,
        states=_csv_set(a.states),
        max_tuition=a.max_tuition,
        ownership=_csv_set(a.ownership),
        exclude_single_gender=not a.keep_single_gender,
        gre_policies=gre,
    )
    _save(picked, a.out)


def cmd_programs(a: argparse.Namespace) -> None:
    key = scorecard.api_key()
    levels = {filters.DOCTORAL} if a.phd_only else {filters.MASTERS, filters.DOCTORAL}
    schools = _load(a.input)
    kept = []
    for i, s in enumerate(schools, 1):
        progs = filters.graduate_cs_programs(scorecard.fetch_programs(key, s["id"]), levels)
        if progs:
            kept.append({**s, "cs_programs": progs})
        if i % 25 == 0:
            print(f"  checked {i}/{len(schools)}")
        time.sleep(0.1)
    _save(kept, a.out)


def cmd_table(a: argparse.Namespace) -> None:
    schools = sorted(_load(a.input), key=lambda s: (s.get("state") or "", s.get("name") or ""))
    if a.csv:
        cols = ["name", "city", "state", "ownership", "admission_rate", "out_of_state_tuition", "url"]
        w = csv.DictWriter(sys.stdout, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(schools)
        return
    for i, s in enumerate(schools, 1):
        print(f"{i:>3}. {s['name']} ({s.get('city')}, {s.get('state')})")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="gradfinder", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("fetch", help="download every US school that awards graduate degrees")
    f.add_argument("--out", default="schools.json")
    f.set_defaults(run=cmd_fetch)

    g = sub.add_parser("filter", help="narrow a school list down")
    g.add_argument("input", nargs="?", default="schools.json")
    g.add_argument("--out", default="shortlist.json")
    g.add_argument("--min-cs-share", type=float, default=0.0, help="share of degrees in CS, 0 to 1 (default: any CS)")
    g.add_argument("--states", help="comma-separated, e.g. CA,NY,MA")
    g.add_argument("--ownership", help="comma-separated: Public, Private Non-Profit, Private For-Profit")
    g.add_argument("--max-tuition", type=float, help="maximum out-of-state tuition in USD")
    g.add_argument("--gre", help="CSV of name,gre you checked by hand; keeps GRE optional or not accepted")
    g.add_argument("--keep-single-gender", action="store_true", help="keep men-only and women-only colleges")
    g.set_defaults(run=cmd_filter)

    a = sub.add_parser("programs", help="keep schools with a master's or PhD in computing, data science or AI")
    a.add_argument("input", nargs="?", default="shortlist.json")
    a.add_argument("--out", default="programs.json")
    a.add_argument("--phd-only", action="store_true", help="only schools with a doctoral program")
    a.set_defaults(run=cmd_programs)

    t = sub.add_parser("table", help="print a numbered list or CSV")
    t.add_argument("input", nargs="?", default="shortlist.json")
    t.add_argument("--csv", action="store_true")
    t.set_defaults(run=cmd_table)

    args = p.parse_args(argv)
    args.run(args)
