---
title: "MOD-01: Catalog to Rust"
labels: demo,mod
---

**Use case:** Modernization  
**Technology:** Go -> Rust (catalog)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/mod-01`  
**Environment:** local Docker Compose

## Requirement

Port the Go Catalog service to Rust. Preserve API contracts, database behavior and health endpoints.

## Acceptance criteria

Compare responses with the Go baseline using shared contract tests. Run Rust, integration and shopping tests.

## Instructions

Start from the recorded baseline SHA. Create a separate story branch and implement only this requirement. Preserve existing integrations. Run applicable unit, integration and end-to-end tests. Open a PR against demo-baseline-v1 and leave it unmerged. Never modify main or the baseline. Report test evidence and any limitations. Deploy only to the approved test environment.

Regression commands (run from the repository root, with the stack up for e2e):

```bash
yarn nx run-many -t test --projects=tag:service
yarn nx run-many -t test:integration --projects=tag:service
docker compose --project-directory src/app up --build --detach --wait
bash src/e2e/scripts/run-docker.sh --network app_default 'http://ui:8080'
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results into the PR.
