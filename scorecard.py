"""Summarize fictional, non-overlapping launch cohorts from an input CSV."""
import argparse
import csv
from pathlib import Path

FIELDS = ('eligible_workspaces', 'demo_clicks', 'first_generation_7d')


def summarize(reader):
    rows = csv.DictReader(reader)
    if rows.fieldnames is None or not {'cohort', *FIELDS}.issubset(rows.fieldnames):
        raise ValueError('Missing cohort or metric column')
    seen = set()
    results = []
    for line, row in enumerate(rows, start=2):
        name = (row['cohort'] or '').strip()
        if not name or name in seen:
            raise ValueError(f'Line {line}: missing or duplicate cohort')
        try:
            eligible, clicks, activated = (int(row[key]) for key in FIELDS)
        except (ValueError, TypeError) as exc:
            raise ValueError(f'Line {line}: counts must be integers') from exc
        if eligible <= 0 or not 0 <= clicks <= eligible or not 0 <= activated <= eligible:
            raise ValueError(f'Line {line}: counts must be within the eligible cohort')
        seen.add(name)
        results.append((name, eligible, clicks / eligible, activated / eligible))
    if not results:
        raise ValueError('No data rows')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    try:
        with args.file.open(encoding='utf-8', newline='') as handle:
            results = summarize(handle)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f'{"Cohort":<25} {"Eligible":>8} {"Demo click":>12} {"7d activation":>15}')
    for name, eligible, demo_rate, activation_rate in results:
        print(f'{name:<25} {eligible:>8} {demo_rate:>12.1%} {activation_rate:>15.1%}')


if __name__ == '__main__':
    main()
