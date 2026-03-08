---
name: global-holidays
description: >-
  Check, list, and work with public holidays for any country or subdivision.
  Use when asked about holidays, business days, working days, or whether a date
  is a public holiday. Covers 249 countries via ISO 3166-1 codes.
author: yting27
version: 1.0.0
triggers:
  - "is this a holiday"
  - "list holidays"
  - "public holidays"
  - "working days"
  - "business days"
  - "holiday calendar"
  - "skip holidays"
  - "next holiday"
metadata: {"clawdbot":{"emoji":"🗓️","requires":{"bins":["uv"]},"install":[{"id":"uv","kind":"pip","package":"uv","bins":["uv"],"label":"Install uv (Python runner)"}]}}
---

# Global Holidays

Query public holidays for any country or subdivision. Powered by the Python `holidays` library. No API key required — all data is generated locally.

## Commands

All commands use `uv run --script` so dependencies are installed automatically — no manual `pip install` needed.

### 1) List Holidays (`list`)

```bash
uv run --script {baseDir}/scripts/holidays_cli.py list US
uv run --script {baseDir}/scripts/holidays_cli.py list US 2025
uv run --script {baseDir}/scripts/holidays_cli.py list DE --subdiv BY
uv run --script {baseDir}/scripts/holidays_cli.py list JP --lang ja --json
```

### 2) Check a Date (`check`)

```bash
uv run --script {baseDir}/scripts/holidays_cli.py check US 2025-12-25
uv run --script {baseDir}/scripts/holidays_cli.py check GB 2025-08-25 --subdiv ENG
```

### 3) Holidays in a Date Range (`range`)

```bash
uv run --script {baseDir}/scripts/holidays_cli.py range US 2025-01-01 2025-03-31
uv run --script {baseDir}/scripts/holidays_cli.py range KR 2025-09-01 2025-12-31 --json
```

### 4) Count Working Days (`workdays`)

Counts weekdays minus public holidays in a range.

```bash
uv run --script {baseDir}/scripts/holidays_cli.py workdays US 2025-01-01 2025-12-31
uv run --script {baseDir}/scripts/holidays_cli.py workdays DE 2025-06-01 2025-06-30 --subdiv BY
```

### 5) List Supported Countries (`countries`)

```bash
uv run --script {baseDir}/scripts/holidays_cli.py countries
uv run --script {baseDir}/scripts/holidays_cli.py countries --json
```

### 6) List Available Languages (`languages`)

```bash
uv run --script {baseDir}/scripts/holidays_cli.py languages
```

## Common Options

| Flag | Description |
|------|-------------|
| `--subdiv CODE` | ISO 3166-2 subdivision (e.g. `CA`, `TX`, `BY`, `ENG`) |
| `--lang CODE` | Language for holiday names (e.g. `en`, `de`, `ms_MY`) |
| `--no-observed` | Exclude observed holidays (weekend → Monday shifts) |
| `--custom FILE` | Merge custom holidays from a JSON file |
| `--json` | Output as JSON |

## Examples

**"Is March 8 a holiday in Germany?"**
```bash
uv run --script {baseDir}/scripts/holidays_cli.py check DE 2025-03-08
```

**"How many working days in Q1 2025 for the US?"**
```bash
uv run --script {baseDir}/scripts/holidays_cli.py workdays US 2025-01-01 2025-03-31
```

**"List all Japanese holidays in 2025 in Japanese"**
```bash
uv run --script {baseDir}/scripts/holidays_cli.py list JP 2025 --lang ja
```

**"What subdivisions does Canada support?"**
```bash
uv run --script {baseDir}/scripts/holidays_cli.py countries --json | python3 -c "import sys,json; print(json.loads(sys.stdin.read())['CA'])"
```

## Country Code Examples

- US stocks / business: `US` (subdivisions: `CA`, `NY`, `TX`, …)
- UK: `GB` (subdivisions: `ENG`, `SCT`, `WLS`, `NIR`)
- Germany: `DE` (subdivisions: `BY`, `NW`, `BE`, …)
- Japan: `JP` · South Korea: `KR` · India: `IN`
- Brazil: `BR` · Mexico: `MX` · Australia: `AU`

## Custom Holidays

If the user provides a JSON file with custom dates, pass it via `--custom`:

```json
{
  "2025-07-10": "Company Retreat",
  "2025-10-01": "Team Offsite"
}
```

```bash
uv run --script {baseDir}/scripts/holidays_cli.py list US 2025 --custom /path/to/custom.json
```

## Notes

- Requires `uv` to be installed and available in PATH.
- Dependencies (`holidays` package) are resolved automatically by `uv run --script`.
- Covers 249 countries with subdivision support via ISO 3166-2.
- Holiday names can be localized — use the `languages` command to check availability.
