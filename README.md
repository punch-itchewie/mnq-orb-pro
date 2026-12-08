# MNQ ORB Pro

A systematic-trading research and execution platform built end-to-end by one developer:
production market-data ingestion, a verified backtest engine, and a frozen live specification.
Built in the open — this repo is the README-first version intended to be read.

> **Why this repo exists:** I built this to prove I can own a system from raw data to
> change-controlled live release — the same discipline I'd bring to business-critical
> software. Every claim below is reproducible from the code and data checks in this repo.

---

## What it does

Ingests 3 years of 1-minute CME futures data (MNQ, MES) from the **Databento** production
REST API, engineers continuous contracts, runs an **opening-range breakout (ORB)** strategy
through a custom backtest engine, and releases to a frozen live specification only after a
six-study verification series.

## Key results

| Claim | Evidence |
|---|---|
| Every published checkpoint reproduced exactly | `verification/checkpoints.md` — re-run diff, zero drift |
| Trade decisions valid to the tick | Independent second-source validation (`verification/source_crosscheck.md`) |
| A single fill-convention choice was worth **~35% of simulated PnL** | Root-cause analysis + fix, documented in `docs/fill_convention_bug.md` |
| Live deployment under change control | Frozen spec: parameters locked pre-deployment, historical tests read-only |

## Architecture

```
raw feed (Databento GLBX MDP3, 1-min OHLCV)
        │
        ▼
┌───────────────────┐   auth, session handling, rate limits,
│  ingestion/       │   cost-tracked pulls, schema validation
│  (REST API)       │
└─────────┬─────────┘
          ▼
┌───────────────────┐   continuous contracts, calendar handling,
│  data engineering │   second-source cross-validation
└─────────┬─────────┘
          ▼
┌───────────────────┐   event-driven fills, per-instrument transaction
│  backtest engine  │   costs calibrated from raw data
└─────────┬─────────┘
          ▼
┌───────────────────┐   100+ config grids, checkpoint reproduction,
│  verification     │   six-study release gate
└─────────┬─────────┘
          ▼
   frozen live specification (change-controlled)
```

## Tech stack

- **Python** — pandas, NumPy, Jupyter; version-controlled, reproducible
- **Databento** — institutional market-data REST API
- **QuantConnect LEAN** — secondary framework, Certification 101 (US Equities) completed
- **Git** — every checkpoint is a documented, reproducible commit
- **AI-assisted development** — built with Claude Code / Copilot-style agents; **every
  generated line independently verified against primary source data before it ships**.
  AI output is treated as a pull request to review, never code to merge blind.

## Engineering principles

1. **Every result is a hypothesis** — validated against primary source data, never third-party claims.
2. **Fix root causes, not symptoms.** The ~35% fill bug is the case study: the engine was
   "working"; the convention was wrong. Documented fix, regression test added.
3. **Cost-first design.** Transaction costs calibrated from raw data (MNQ ≈ 0.05× the
   opening-range width vs MES ≈ 0.3×) — downstream design was reshaped by measured reality.
4. **No silent changes.** Frozen specs, locked parameters, written post-release reviews.
5. **The check is the product.** Golden-set regression suites, field-level accuracy metrics,
   100+ configuration validation grids.

## Repository layout

```
ingestion/      Databento REST client, auth, cost accounting, validation
engineering/    continuous contracts, calendar logic, cross-validation
engine/         event-driven backtest engine, fill model, cost model
verification/   checkpoint suite, config grids, six-study release gate
docs/           design decisions, the fill-convention case study, frozen spec
```

## Verification highlights

- **Checkpoint reproduction:** all published numbers regenerate bit-for-bit from the repo.
- **Second-source agreement:** all trade decisions matched against an independent data source, tick for tick.
- **Sensitivity analysis:** strategy behaviour mapped across 100+ configuration grids —
  edges separated from lucky backtests before any live capital.

## Roadmap

- [ ] Execution adapter for live order routing (paper → small size)
- [ ] Monitoring/alerting on live-spec drift
- [ ] Port of core engine components to C#/.NET as a learning exercise

## About

Built by **Ahi Hape** (Glenbrook, Auckland). Career-changer into software development —
35 years of prior professional life running businesses, managing Fletcher Residential
builds, and lecturing at Unitec. This platform is the proof-of-work.

📫 high3pointer@gmail.com · Open to junior/graduate software roles — happy to walk
through the system live rather than just read about it.
