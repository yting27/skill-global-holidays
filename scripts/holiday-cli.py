#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["holidays>=0.58"]
# ///
"""
CLI for querying public holidays by country, subdivision, and date range.
Powered by the `holidays` Python library.
"""

import argparse
import json
import sys
from datetime import date, datetime

import holidays as hol


def parse_date(s: str) -> date:
    """Parse YYYY-MM-DD string to date."""
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid date: {s!r}  (expected YYYY-MM-DD)")


def cmd_list(args):
    """List all holidays for a country/year."""
    h = hol.country_holidays(
        args.country,
        subdiv=args.subdiv,
        years=args.year,
        observed=not args.no_observed,
        language=args.lang,
    )
    if args.custom:
        h.update(_load_custom(args.custom))

    rows = [{"date": str(d), "name": n} for d, n in sorted(h.items())]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for r in rows:
            print(f"{r['date']}  {r['name']}")
    print(f"\nTotal: {len(rows)} holidays")


def cmd_check(args):
    """Check whether a specific date is a holiday."""
    h = hol.country_holidays(
        args.country,
        subdiv=args.subdiv,
        observed=not args.no_observed,
        language=args.lang,
    )
    if args.custom:
        h.update(_load_custom(args.custom))

    name = h.get(args.date)
    if name:
        print(f"✅ {args.date} is a holiday: {name}")
    else:
        print(f"❌ {args.date} is NOT a holiday in {args.country}")


def cmd_range(args):
    """List holidays within a date range."""
    start_year = args.start.year
    end_year = args.end.year
    h = hol.country_holidays(
        args.country,
        subdiv=args.subdiv,
        years=list(range(start_year, end_year + 1)),
        observed=not args.no_observed,
        language=args.lang,
    )
    if args.custom:
        h.update(_load_custom(args.custom))

    rows = [
        {"date": str(d), "name": n}
        for d, n in sorted(h.items())
        if args.start <= d <= args.end
    ]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for r in rows:
            print(f"{r['date']}  {r['name']}")
    print(f"\nTotal: {len(rows)} holidays between {args.start} and {args.end}")


def cmd_countries(args):
    """List all supported countries (and their subdivisions)."""
    supported = hol.list_supported_countries(include_aliases=True)
    if args.json:
        print(json.dumps(supported, ensure_ascii=False, indent=2))
    else:
        for code, subdivs in sorted(supported.items()):
            subdivs_str = ", ".join(subdivs) if subdivs else "(none)"
            print(f"{code}: {subdivs_str}")
    print(f"\nTotal: {len(supported)} countries")


def cmd_languages(args):
    """List countries with localized holiday names."""
    localized = hol.list_localized_countries(include_aliases=True)
    if args.json:
        print(json.dumps(localized, ensure_ascii=False, indent=2))
    else:
        for code, langs in sorted(localized.items()):
            print(f"{code}: {', '.join(langs)}")
    print(f"\nTotal: {len(localized)} countries with localization")


def cmd_workdays(args):
    """Count working days (excluding weekends + holidays) in a date range."""
    start_year = args.start.year
    end_year = args.end.year
    h = hol.country_holidays(
        args.country,
        subdiv=args.subdiv,
        years=list(range(start_year, end_year + 1)),
        observed=not args.no_observed,
    )
    if args.custom:
        h.update(_load_custom(args.custom))

    from datetime import timedelta

    total_days = 0
    work_days = 0
    holiday_days = 0
    current = args.start
    while current <= args.end:
        total_days += 1
        is_weekend = current.weekday() >= 5
        is_holiday = current in h
        if not is_weekend and not is_holiday:
            work_days += 1
        if is_holiday and not is_weekend:
            holiday_days += 1
        current += timedelta(days=1)

    print(f"Period     : {args.start} → {args.end}")
    print(f"Total days : {total_days}")
    print(f"Work days  : {work_days}")
    print(f"Weekends   : {total_days - work_days - holiday_days}")
    print(f"Holidays   : {holiday_days} (weekday holidays only)")


def _load_custom(path: str) -> dict:
    """Load custom holidays from a JSON file."""
    from pathlib import Path

    p = Path(path)
    if not p.exists():
        print(f"Warning: custom holidays file not found: {path}", file=sys.stderr)
        return {}
    with open(p) as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(
        prog="holidays_cli",
        description="Query public holidays for any country.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- Shared arguments ---
    def add_common(p, need_country=True):
        if need_country:
            p.add_argument("country", help="ISO 3166-1 alpha-2 country code (e.g. US, GB, DE)")
        p.add_argument("--subdiv", help="ISO 3166-2 subdivision code (e.g. CA, TX, BY)")
        p.add_argument("--lang", help="ISO 639-1 language code for holiday names (e.g. en, de)")
        p.add_argument("--no-observed", action="store_true", help="Exclude observed holidays")
        p.add_argument("--custom", help="Path to custom holidays JSON file")
        p.add_argument("--json", action="store_true", help="Output as JSON")

    # list
    p_list = sub.add_parser("list", help="List all holidays for a country/year")
    add_common(p_list)
    p_list.add_argument("year", type=int, nargs="?", default=date.today().year, help="Year (default: current)")
    p_list.set_defaults(func=cmd_list)

    # check
    p_check = sub.add_parser("check", help="Check if a date is a holiday")
    add_common(p_check)
    p_check.add_argument("date", type=parse_date, help="Date to check (YYYY-MM-DD)")
    p_check.set_defaults(func=cmd_check)

    # range
    p_range = sub.add_parser("range", help="List holidays in a date range")
    add_common(p_range)
    p_range.add_argument("start", type=parse_date, help="Start date (YYYY-MM-DD)")
    p_range.add_argument("end", type=parse_date, help="End date (YYYY-MM-DD)")
    p_range.set_defaults(func=cmd_range)

    # workdays
    p_work = sub.add_parser("workdays", help="Count working days in a date range")
    add_common(p_work)
    p_work.add_argument("start", type=parse_date, help="Start date (YYYY-MM-DD)")
    p_work.add_argument("end", type=parse_date, help="End date (YYYY-MM-DD)")
    p_work.set_defaults(func=cmd_workdays)

    # countries
    p_countries = sub.add_parser("countries", help="List all supported countries")
    p_countries.add_argument("--json", action="store_true", help="Output as JSON")
    p_countries.set_defaults(func=cmd_countries)

    # languages
    p_langs = sub.add_parser("languages", help="List countries with localized names")
    p_langs.add_argument("--json", action="store_true", help="Output as JSON")
    p_langs.set_defaults(func=cmd_languages)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
