---
title: "MOD-10: Observability"
labels: demo,mod
---

**Use case:** Modernization  
**Technology:** OpenTelemetry  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/mod-10`  
**Environment:** local Docker Compose

## Requirement

Improve structured logs, metrics or traces for one service using the existing instrumentation.

## Acceptance criteria

Verify telemetry appears and no sensitive values are logged.

## Code to change

Start from these files in `retail-store-sample-app` (paths from the repository root):

- [`src/cart/src/main/resources/application.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/resources/application.yml): Java service telemetry settings (cart; same for orders and ui)
- [`src/catalog/main.go`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/main.go): Go service OpenTelemetry setup
- [`src/app/otel-collector-config.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/app/otel-collector-config.yml): collector pipeline for local tracing
- [`src/app/docker-compose.tracing.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/app/docker-compose.tracing.yml): local tracing stack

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
# Environment tests (devin-ai-demos/env-tests), with the stack up:
[ -d ../devin-ai-demos ] || git clone https://github.com/knadendla/devin-ai-demos ../devin-ai-demos
(cd ../devin-ai-demos/env-tests && npm ci && npx playwright install chromium \
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components all)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR.
