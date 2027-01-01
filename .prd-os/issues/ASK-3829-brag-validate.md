---
id: ASK-3829-brag-validate
title: prd-os ledgers as fragments (one file per row), and the two mechanical close blockers fixed in the runner
status: in-progress
priority: p1
parent_prd: linear:ASK-3829
allowed_files:
  - .github/workflows/validate.yml
  - scripts/test_validate_workflow.py
disallowed_files: []
required_checks:
  - python3 -m pytest -q scripts/test_validate_workflow.py
  - node scripts/check-docs.mjs
  - python3 -m pytest -q scripts/test_security_page.py
required_reviews: []
work_order: stated
new_files:
  - .github/workflows/validate.yml
  - scripts/test_validate_workflow.py
run_step: "after the merge a new pull request without an order reads kipi/road WAITING and one with a closed order reads GREEN, both without the button"
serves: "The lock (required check kipi/road) is on in brag: a change without a closed order is held, one with a closed order passes."
still_open: "nothing"
---
<!-- generated-by: prd_split.py prd=linear:ASK-3829 finding=linear-dor at=2027-01-01T01:06:24Z -->

# prd-os ledgers as fragments (one file per row), and the two mechanical close blockers fixed in the runner

## Context

Parent PRD: `https://linear.app/ask-consulting/issue/ASK-3829`

## Acceptance

Every new pull request of this project gets its answer of kipi/road by itself. GitHub blocks the event road.yml would use here (pull_request_target, on public repositories), so the answer is asked for by the end of a tests workflow, which also runs the project's own checks.

The PR stays under 300 changed lines, tests counted. When a review names a fault, look for the same fault
everywhere and answer each place.

## Work order

Outcome: Every new pull request of this project gets its answer of kipi/road by itself. GitHub blocks the event road.yml would use here (pull_request_target, on public repositories), so the answer is asked for by the end of a tests workflow, which also runs the project's own checks.
Readers: searched workflow_run in road.yml; found that it listens to the workflows validate and PRD + Issue gates; missing: either of them in this project
Writers: road-repair.py writes kipi/road; this workflow writes nothing
Callers: GitHub Actions, on each pull request and each push to main
Copies: none
Deliberate break: without the workflow, or with another name, test_validate_workflow.py is red; pull request 10 got no answer in this project on 2026-12-31: both runs of road.yml ended as startup_failure
Live check: after the merge a new pull request without an order reads kipi/road WAITING and one with a closed order reads GREEN, both without the button

## Deliverables

<!-- Check each box when it ships. -->
- [ ] prd-os ledgers as fragments (one file per row), and the two mechanical close blockers fixed in the runner
