---
id: ASK-3829-brag-lock
title: prd-os ledgers as fragments (one file per row), and the two mechanical close blockers fixed in the runner
status: in-progress
priority: p1
parent_prd: linear:ASK-3829
allowed_files:
  - .github/workflows/road.yml
  - .prd-os/config.json
disallowed_files: []
required_checks:
  - grep -qF 'road-repair.py --run-head' .github/workflows/road.yml
  - python3 -m json.tool .prd-os/config.json
required_reviews: []
work_order: stated
new_files:
  - .github/workflows/road.yml
  - .prd-os/config.json
run_step: "after the merge a new pull request gets an answer of kipi/road by itself, without the button; only then the check is required on main"
serves: "The lock (required check kipi/road) is on in brag: a change without a closed order is held, one with a closed order passes."
still_open: "the setting itself and the proof with one held and one passed pull request come after the merge"
---
<!-- generated-by: prd_split.py prd=linear:ASK-3829 finding=linear-dor at=2027-01-01T00:34:31Z -->

# prd-os ledgers as fragments (one file per row), and the two mechanical close blockers fixed in the runner

## Context

Parent PRD: `https://linear.app/ask-consulting/issue/ASK-3829`

## Acceptance

Every pull request of this project gets an answer of the work order judge, kipi/road, and an order can be opened here.

The PR stays under 300 changed lines, tests counted. When a review names a fault, look for the same fault
everywhere and answer each place.

## Work order

Outcome: Every pull request of this project gets an answer of the work order judge, kipi/road, and an order can be opened here.
Readers: searched kipi/road, road.yml, road-repair.py; found the judge in kipi-system (public), which this workflow checks out at its main; missing: a workflow here that asks it
Writers: road-repair.py writes the commit status kipi/road; no other job here does
Callers: GitHub Actions, on each pull request. This repo has no tests workflow, so by pull_request_target, which asks for the repo variable KIPI_ROAD_ALONE=1; it was set on 2026-12-31 (gh variable list -R assafkip/brag)
Copies: q-system/.q-system/project-road.yml in kipi-system is the source; this file is its exact copy
Deliberate break: without the file the test is red and no pull request gets an answer
Live check: after the merge a new pull request gets an answer of kipi/road by itself, without the button; only then the check is required on main

## Deliverables

<!-- Check each box when it ships. -->
- [ ] prd-os ledgers as fragments (one file per row), and the two mechanical close blockers fixed in the runner
