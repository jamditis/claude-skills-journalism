# Costs

A transparent breakdown of what this can cost, so you can size it before you turn
it on. Two things set the bill: what each run is billed against, and how many runs
you fire. Everything below is one of those two.

Pricing and plan terms move. Treat the specifics here as a prompt to check your
own current plans, not as a quote.

## What each run is billed against

The biggest lever is which credential your CLIs use.

- **A subscription** (Claude Code on a Claude plan; Codex via a ChatGPT login):
  each run draws against a flat monthly plan. One more wake costs nothing extra
  until you reach the plan's limits.
- **A metered API key** (`ANTHROPIC_API_KEY`, an OpenAI API key): every token is
  pay-as-you-go. An unattended loop firing on a schedule bills continuously.

If an API key is set in your environment, confirm which auth mode each CLI is
actually using before you schedule anything, the worker and the reviewer both.
Don't assume the subscription login wins; check, because a metered key billing in
the background is the surprise you're trying to avoid.

## The high end

Maxed out, a metered API key, a wake every 15 minutes around the clock, top
reasoning effort, no hard timeout, this is a loop that can run a meaningful
monthly bill on its own, because it's paying per token for ~100 sessions a day,
each running as long as it likes. That's the ceiling. The rest of this file is how
far below it you choose to sit.

## What I run

For reference, not as a recommendation:

- Both CLIs (worker and reviewer) on subscriptions, so the marginal cost of a wake
  is effectively zero.
- An hourly wake during work hours only, about 13 sessions a day, not 100.
- Work at a real reasoning effort; review at an effort scaled to risk, low for
  trivial changes (a fast literal read is what catches typos and slips) and high
  for behavior, security, or data changes.
- A reviewer from a different provider than the worker, both on subscriptions.
- One issue per session. On metered billing, a hard timeout (90 minutes is a
  reasonable start) keeps any single run from spending much before a human sees
  the result.
- Review runs locally in the session rather than as a CI job, which keeps it off
  metered Actions minutes on private repos.

That setup does real work daily and stays inside flat-rate plans.

## Calibrating to your needs

Each of these is a dial in `config.yaml`, turn it toward cheaper or toward more,
to taste:

- **Cadence** (`schedule.wake.cron`), the largest dial. Hourly during work hours
  is ~13 runs a day; every 15 minutes is ~50.
- **Active hours**, a narrower window is fewer runs.
- **Effort** (`model.work_effort`, `model.review_effort`), higher tiers cost more
  per run and take longer.
- **One issue per session** (built in), bounds how much any single wake can do.
- **Hard timeout** (`schedule.timeouts.hard_minutes`), the backstop on a runaway
  session. It is a cost control, not a quality control: it can also cut off long,
  legitimate work. On a flat subscription, a single-flight lease with a check for
  real session loss (see "A persistent attendant" in `BUILD-WITH-YOUR-AGENT.md`)
  bounds concurrency without killing a run that is still making progress. On
  metered billing, keep the hard timeout.

If you're on metered billing and want a firm ceiling, the practical budget is
cadence × effort × timeout: fewer runs, lower effort, and a shorter cap each
multiply down the worst case.

## Estimate it

To turn those dials into a number before you arm the loop:

```
python3 estimate_cost.py config.yaml          # reads your config
python3 estimate_cost.py --cron "*/15 7-19 * * *" --work-effort high
```

It prints estimated runs per day, runs per month, and a monthly cost range for
subscription vs. metered billing side by side, so the gap is concrete. The same
math runs in the browser at `cost-estimator.html`, no setup. The price
assumptions live in one editable block at the top of `estimate_cost.py`. The
subscription defaults assume the common plan tiers, a $100/mo worker plan and a
$20/mo reviewer plan (Claude Max 5x and ChatGPT Plus), so swap in the price of
the plan you're actually on, and replace the metered figures with your observed per-session
token use.

## Billing rules to know

Checked in December 2026. Check the current terms for your own accounts:

- **Unattended Claude runs use your plan.** `claude -p`, the mode this loop runs
  in, draws on the same limits as your interactive sessions. Anthropic announced
  a separate credit for these runs and then
  [paused that change](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)
  in June 2026, so read that page again before you raise the cadence.
- **An API key wins over your plan.** When `ANTHROPIC_API_KEY` is set, `claude -p`
  [always uses it](https://code.claude.com/docs/en/authentication) and bills per
  token. Unset it in the environment of the scheduler if you want the plan.
- **Some Claude plans include API credits.** Max, Ultra, and Team plans get
  [monthly API credits](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans).
  They apply only to calls with an API key from the linked Console organization,
  not to runs on the subscription login.
- **Copilot review has two meters.** GitHub
  [bills Copilot in AI Credits](https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/)
  since June 1, 2026, and Copilot code review also uses Actions minutes on private
  repos. A local review through Claude Code or Codex uses neither. A local
  review through Copilot CLI still uses AI Credits.
