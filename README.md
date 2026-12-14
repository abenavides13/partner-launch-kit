# Partner Launch Kit

An AI-assisted work sample for planning a joint launch of an image model integration. The companies, integration, and campaign figures are fictional. This is a standalone example, not material from a past employer or a claim of past results.

**Launch scenario.** A creative workflow app adds an image model that can use a reference image to create variations of a product shot. The launch targets creative operations leads at e-commerce teams. The first thing we want an eligible workspace to do is generate one usable variation, not simply watch the demo.

## How I'd run it

1. **Agree on the story.** Product validates the demo and its limitations; the model partner signs off on names, attribution, and claims; both marketing teams agree on the audience, CTA, and distribution. The message: test three creative directions from one approved reference before investing in a full shoot. Don't claim exact logo fidelity or promise time savings we haven't measured.
2. **Make one demo carry the launch.** Record a walkthrough with an invented product and a consented or original reference. From it, create a landing page, one clip per partner, an email to eligible workspaces, and a short integration guide. The model partner explains availability and what the model does; the app partner shows where users can try it. Use tagged links for distribution, not as proof of causality.
3. **Separate launch interest from product activation.** Report unique eligible workspaces with a first successful generation in seven days. Compare channel engagement separately, and look at repeat use in fourteen days. Don't add accounts across channels without deduplicating them.
4. **Make a decision.** If demo interest is high but activation is low, inspect the step from the demo to the first generation. If a cohort activates but doesn't come back, investigate what the second use case is before spending on a bigger launch.

## What's included

- [Launch brief and example copy](launch-brief.md)
- [Example campaign scoreboard](scoreboard.csv)
- [Executable scoreboard](scorecard.py) and [tests](test_scorecard.py)

### Run it

Requires Python 3.9+ and no external packages or API keys.

```bash
python3 scorecard.py scoreboard.csv
python3 -m unittest -v
```

The illustrative rows represent distinct, preassigned cohorts with seven days of observation. `first_generation_7d / eligible_workspaces` is an adoption rate; `demo_clicks / eligible_workspaces` is an engagement rate. Demo clicks in this fixture are deduplicated by workspace. These are descriptive rates, not a randomized lift study. The script intentionally doesn't aggregate cohorts.
