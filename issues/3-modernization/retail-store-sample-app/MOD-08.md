---
title: "MOD-08: Terraform"
labels: demo,mod,needs-cloud-env
---

**Use case:** Modernization  
**Technology:** Terraform  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/mod-08`  
**Environment:** approved cloud test environment (EKS) — not Docker Desktop

## Requirement

Upgrade one selected provider or module in the infrastructure fork. Review state and plan in a sandbox.

## Acceptance criteria

Plan is reviewed for replacements and unexpected changes. Apply only with separate approval.

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (all): `all folders`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components all
```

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
