# Environment tests

Playwright tests that run against a deployed environment: a Torque ephemeral
environment in CI, or a local stack. They only use each app's public URL.

```
env-tests/
├── run.sh                      picks the folders to run and writes the report
├── playwright.config.ts        "ui" project (*.ui.spec.ts, Chromium) and "api" project (*.api.spec.ts)
├── lib/                        shared helpers
├── retail-store-sample-app/    backends reached through the UI's /proxy/<service> routes
│   ├── _smoke/  ui/  catalog/  cart/  checkout/  orders/
│   └── tests-map.txt
├── microservices-demo/         gRPC backends reached through the frontend's HTTP routes
│   ├── _smoke/  frontend/  productcatalogservice/  currencyservice/  cartservice/
│   │   checkoutservice/  recommendationservice/  shippingservice/
│   └── tests-map.txt
└── opentelemetry-demo/         backends reached through the frontend's /api routes
    ├── _smoke/  frontend/  frontend-proxy/  product-catalog/  cart/  checkout/
    │   currency/  shipping/  recommendation/  ad/
    └── tests-map.txt
```

Each app has one folder per component. UI components have browser tests
(`*.ui.spec.ts`); backend components have API tests (`*.api.spec.ts`). `_smoke`
always runs.

## Choosing what runs

`run.sh --components` takes the components a change touched (the names in the
app repo's `torque/components.txt`). `tests-map.txt` maps each one to the test
folders that exercise it, for example a `cartservice` change also runs the
checkout tests. `--components all` runs everything; an empty list runs only
`_smoke`. A component with no mapping and no folder runs the full suite.

## Run locally

```bash
cd env-tests
npm ci
npx playwright install chromium

./run.sh --repo retail-store-sample-app --url http://localhost:8888            # scripts/up.sh
./run.sh --repo opentelemetry-demo --url http://localhost:8080 --components checkout
./run.sh --repo microservices-demo --url http://localhost:8090 --types api
```

Results are written to `results/` (override with `RESULTS_DIR`): an HTML report,
`junit.xml`, `results.json` and a one-line `summary.md`.
`npx playwright show-report results/html` opens the report.

## In CI

Each app's `.github/workflows/torque-ephemeral.yml(.yaml)` checks out this
repository after Torque reports the environment's `app_url`, then runs
`run.sh` with the components the branch changed. Manual runs can choose
`test_scope` (`changed` or `all`) and `test_types` (`both`, `ui` or `api`).
The report is uploaded as the `env-tests-<branch|baseline>` artifact.

Baseline status, checked against local stacks of the `demo-baseline-v1` code:

| App | Tests | Result |
|---|---|---|
| retail-store-sample-app | 16 | all pass |
| microservices-demo | 14 | all pass |
| opentelemetry-demo | 19 | all pass (see note) |

Note: locally, the upstream Compose memory limit of 20M can kill
`product-catalog` and `checkout` under load (exit 137). The Helm chart used by
Torque sets its own limits; raise the Compose limits if you test against a
local `make start`.
