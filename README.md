# Launch Adoption Report

**Can we tell who actually used a new product feature after we announced it?** This small data workflow shows how to go from separate source feeds to a follow-up report. The example is a fictional launch of an image-variation feature. All inputs, dates, roles, rules, and outcomes in this demo are synthetic; no employer datasets, schemas, or code were used. The sample was built with AI assistance.

**[See a generated report](example-adoption-report.md)** · [Inspect the SQL](adoption.sql) · [See the input data](demo-feeds.json)

## What the workflow does

1. **Build the database.** Python loads four mock feeds into a fresh SQLite file: the eligible workspace roster, campaign interactions, product activity, and commercial coverage. It checks row counts and rejects unknown workspace IDs or duplicate event IDs before the report runs.
2. **Analyze adoption in SQL.** Aggregate campaign and product events separately and only then join to the eligible roster. This keeps exactly one row per workspace, even when the same team clicks or generates repeatedly. Use a seven-day window, include eligible workspaces with no events, and count adoption only when the new feature successfully generates an image.
3. **Generate a decision-ready report.** Separate usage from engagement. Route failed attempts to Product, an interested workspace that hasn't tried the feature to its account owner, and an active workspace with an open sales opportunity to Sales. The thresholds and routing are examples, not universal rules.

## A concrete check

The sample has six eligible workspaces. Three clicked and two generated at least one image successfully. One workspace generated twice but counts as one adopter. A click does not count as adoption, and a successful event on a different feature or outside the window does not count either. These signals describe what was observed; they don't show that email caused adoption.

## Run it locally

Python 3.9+; no accounts, API keys, or extra packages.

```bash
python3 run_adoption.py --out demo-output
python3 -m unittest -v test_adoption.py
```

The command creates a new, empty output directory containing `adoption.sqlite` and `adoption-report.md`. Use a different output directory for another run. The database contains only fictional demo records; the Markdown report is designed to be read without touching the database.

The repository also includes an optional [launch brief](launch-brief.md) to show where the report fits in the partner launch workflow.
