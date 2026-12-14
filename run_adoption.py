"""Orchestrate four synthetic feeds into SQLite and a Markdown rollout report."""
import argparse
from datetime import date
import json
from pathlib import Path
import sqlite3
from contextlib import closing

HERE = Path(__file__).resolve().parent
SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE roster (workspace_id TEXT PRIMARY KEY NOT NULL,
                     eligible INTEGER NOT NULL CHECK (eligible IN (0, 1)));
CREATE TABLE campaign (event_id TEXT PRIMARY KEY NOT NULL, workspace_id TEXT NOT NULL
  REFERENCES roster, day TEXT NOT NULL, action TEXT NOT NULL CHECK (action IN ('click','sent')));
CREATE TABLE activity (event_id TEXT PRIMARY KEY NOT NULL, workspace_id TEXT NOT NULL
  REFERENCES roster, day TEXT NOT NULL, feature TEXT NOT NULL,
  outcome TEXT NOT NULL CHECK (outcome IN ('generated','failed')));
CREATE TABLE coverage (workspace_id TEXT PRIMARY KEY NOT NULL REFERENCES roster,
  coverage_team TEXT NOT NULL, open_opportunity INTEGER NOT NULL CHECK (open_opportunity IN (0, 1)));
"""
FEEDS = {'roster': 2, 'campaign': 4, 'activity': 5, 'coverage': 3}


def build(connection, feeds):
    connection.row_factory = sqlite3.Row
    start, end = [date.fromisoformat(d).isoformat() for d in feeds['window']]
    if start >= end:
        raise ValueError('The exclusive end date must follow the start date')
    connection.executescript(SCHEMA)
    with connection:
        for table, width in FEEDS.items():
            rows = feeds[table]
            if table in ('campaign', 'activity'):
                for row in rows:
                    if date.fromisoformat(row[2]).isoformat() != row[2]:
                        raise ValueError('Event dates must use YYYY-MM-DD')
            placeholders = ','.join('?' for _ in range(width))
            connection.executemany(f'INSERT INTO {table} VALUES ({placeholders})', rows)
            if connection.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] != len(rows):
                raise ValueError(f'Row count mismatch: {table}')
        results = connection.execute((HERE / 'adoption.sql').read_text(encoding='utf-8'), {
            'start': start, 'end': end, 'feature': feeds['feature']
        }).fetchall()
        eligible = connection.execute('SELECT COUNT(*) FROM roster WHERE eligible = 1').fetchone()[0]
        if len(results) != eligible or len({r['workspace_id'] for r in results}) != eligible:
            raise ValueError('Expected exactly one report row per eligible workspace')
    return results


def report(feeds, rows):
    clicked = sum(r['clicks'] > 0 for r in rows)
    adopted = sum(r['successes'] > 0 for r in rows)
    failed_only = sum(r['failures'] > 0 and r['successes'] == 0 for r in rows)
    start, end = feeds['window']
    lines = [
        '# Launch adoption report', '', '**Fictional demonstration.**',
        f'Window: {start} to {end} (end exclusive); feature: `{feeds["feature"]}`.', '',
        f'**{len(rows)}** eligible workspaces · **{clicked}** clicked · **{adopted}** adopted '
        f'· **{failed_only}** attempted without success.', '',
        'Adoption means at least one successful generation of the launched feature in the window.',
        'Engagement and adoption are observed signals, not causal attribution.', '',
        '| Workspace | Clicks | Successful generations | Failed attempts | Coverage | Next action |',
        '| --- | ---: | ---: | ---: | --- | --- |'
    ]
    for r in rows:
        parts = [r[key] for key in ('workspace_id', 'clicks', 'successes', 'failures',
                                    'coverage_team', 'next_action')]
        lines.append('| ' + ' | '.join(str(v).replace('|', '&#124;') for v in parts) + ' |')
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=HERE / 'demo-feeds.json')
    parser.add_argument('--out', type=Path, required=True, help='A new directory for this run')
    args = parser.parse_args()
    try:
        feeds = json.loads(args.input.read_text(encoding='utf-8'))
        # Validate and analyze before creating output files.
        with closing(sqlite3.connect(':memory:')) as data:
            rows = build(data, feeds)
            markdown = report(feeds, rows)
            args.out.mkdir(parents=True, exist_ok=False)
            with closing(sqlite3.connect(args.out / 'adoption.sqlite')) as target:
                data.backup(target)
            (args.out / 'adoption-report.md').write_text(markdown, encoding='utf-8')
    except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(f'Created SQLite database and report for {len(rows)} eligible workspaces.')


if __name__ == '__main__':
    main()
