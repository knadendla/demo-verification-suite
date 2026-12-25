---
title: "MOD-07: Kubernetes configuration"
labels: demo,mod,needs-cloud-env
---

**Use case:** Modernization  
**Technology:** Kubernetes / Helm  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/mod-07`  
**Environment:** approved cloud test environment (EKS) — not Docker Desktop

## Requirement

Review one service’s probes and resource settings. Change only settings justified by observed behavior.

## Acceptance criteria

Validate manifests and verify readiness and rollout in a disposable cluster or EKS test environment.

## Code to change

Start from these files in `retail-store-sample-app` (paths from the repository root):

- [`src/cart/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/chart/values.yaml): probes and resource requests/limits
- [`src/catalog/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/chart/values.yaml): probes and resource requests/limits
- [`src/checkout/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/checkout/chart/values.yaml): probes and resource requests/limits
- [`src/orders/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/orders/chart/values.yaml): probes and resource requests/limits
- [`src/ui/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/chart/values.yaml): probes and resource requests/limits
- [`src/cart/chart/templates/deployment.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/chart/templates/deployment.yaml): how probes and resources are rendered (same in each chart)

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
