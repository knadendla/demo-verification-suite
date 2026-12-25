# Devin AI demos

The working project for the Devin engineering evaluation: the story backlog
for all 5 use cases, scripts to build, test and reset the app, and the
evidence from each run.

It lives outside the application repository, so the app's baseline stays
upstream plus the catalog test fix only. The scripts drive the app repo next
to this folder:

```
~/cognition-devin-workshop/
├── Devin_Engineering_Demo_Guide.md   the plan and rationale
├── retail-store-sample-app/          app forks (branch demo-baseline-v1)
├── microservices-demo/
├── opentelemetry-demo/
└── devin-ai-demos/                   this project
    ├── issues/                       in demo order; one folder per app inside each use case
    │   ├── 1-documentation-testing/<app>/   QA-01 … QA-06   (builds the safety net)
    │   ├── 2-feature-development/<app>/     FEAT-01 … FEAT-06
    │   ├── 3-modernization/<app>/           MOD-01 … MOD-10
    │   ├── 4-cve-remediation/<app>/         SEC-01 … SEC-05, CVE-<APP>-<COMPONENT> (generated)
    │   │   ├── <app>/reports/<component>/   Trivy report.md + report.json per baseline image
    │   │   ├── cve-summary.md               counts per app and component
    │   │   └── cve-index.md                 every CVE, where it is, and its fixed version
    │   └── 5-sre-on-call/<app>/             SRE-01 … SRE-06
    ├── scripts/
    │   ├── doctor.sh                 check toolchain, Docker, git and gh
    │   ├── up.sh [--reset]           build and start the app (reset wipes DB volumes)
    │   ├── down.sh [--reset]         stop the app
    │   ├── test-all.sh               unit + integration + e2e, writes evidence
    │   ├── new-story.sh ID           create demo/<id> branch in the story's app from the baseline
    │   ├── create-issues.sh          create GitHub issues in each app fork (dry run by default)
    │   ├── story-env-tests.py        refresh each story's "Environment tests" section and run
    │   ├── story-code.py             refresh each story's "Code to change" section
    │   ├── cve-scan.sh               scan baseline images with Trivy; update reports and CVE stories
    │   └── cve-report.py, cve-stories.py, cve-images.txt   used by cve-scan.sh
    ├── evidence/                     test-all.sh output, one folder per run
    ├── env-tests/                    Playwright UI + API tests for deployed environments (all 3 apps)
    └── RUN_RECORD_TEMPLATE.md        copy per story run
```

Stories live in `issues/<use-case>/<app>/<ID>.md`; the folder name is the app repo
the story (and its GitHub issue) belongs to. Today's stories are for
retail-store-sample-app; add stories for the other apps in their folders. Every
story has an "Environment tests" section listing the `env-tests` folders that
gate its pull request (also added to its regression commands), and a "Code to
change" section with the files to start from. After adding a story, run
`scripts/story-env-tests.py` (add `<!-- env-tests: comp1,comp2 -->` to choose the
components) and add its files to `scripts/story-code.py`, which checks every path
against the app checkout. Generated CVE stories get both sections automatically.

up.sh, down.sh and test-all.sh drive retail-store-sample-app.
To point at a different checkout, set `APP_REPO=/path/to/retail-store-sample-app`.

## CVE reports and stories

The `CVE scan` workflow (every 6 hours, or run it manually) scans each app's
`baseline` images with Trivy, rescanning only images whose digest changed since
the last report, and proposes the results for `issues/4-cve-remediation/` as a pull
request from the `cve-reports` branch (main stays protected; you review and merge):
per-component reports, `cve-summary.md`, `cve-index.md`, and a generated story
`CVE-<APP>-<COMPONENT>.md` for every component with fixable critical or high
CVEs. Those stories use the same format as the hand-written ones, so
`scripts/create-issues.sh --apply CVE-RETAIL-CART` turns one into an issue for
Devin. Stories for components that become clean are removed on the next scan.
Run `scripts/cve-scan.sh` to do the same locally (needs Docker).

Pull request builds in the app repos also scan every image they build and put a
CVE table in the run summary; set the `CVE_FAIL_SEVERITY` variable (for example
`CRITICAL`) in an app repo to block "ready to merge" on fixable findings.

## Environment tests

`env-tests/` holds Playwright UI and API tests, organised by app and component,
that the app repos' Torque workflows run against each ephemeral environment.
See [env-tests/README.md](env-tests/README.md).

## One-time setup

Devin's machine is defined in one place: the app repo's
`.devin/blueprint.yaml` on the baseline branch. It installs the toolchain from
the repo's `.mise.toml` (Java 21, Maven, Go 1.25, Node 22, Yarn 4), plus Docker
and Compose, and gives Devin the build, lint, test, run, e2e and
definition-of-done commands. It has been tested in a clean Ubuntu 24.04
container: tools install, then lint and unit tests pass.

In Devin: Settings > Environment > Blueprints, connect
`knadendla/retail-store-sample-app`, use the git-backed blueprint, and turn on
"Run on every commit". Then start a test session and ask Devin to deploy the
stack with Docker Compose and run the e2e suite. Docker with Compose is
preinstalled on Devin's default image (Ubuntu 22.04), so the whole stack can
run inside Devin's session.

Devin does not see this folder. Everything it needs is in the issue text, the
repo, or the blueprint.

Your machine:

```bash
cd ~/cognition-devin-workshop/retail-store-sample-app
mise trust && mise install        # Java 21, Maven, Go 1.25, Node 22 (from .mise.toml)
yarn install --immutable
cd ../devin-ai-demos
scripts/doctor.sh                 # everything should say ok
```

Scripts load the app's mise toolchain themselves, so they work in any shell.

## Freeze the baseline

```bash
scripts/up.sh
scripts/test-all.sh --label baseline
git -C ../retail-store-sample-app push -u origin demo-baseline-v1
```

Expected baseline: unit and integration pass for all 5 services; e2e 14
passed, 6 pending (search specs; search is disabled by default). Protect
`demo-baseline-v1` and `main` in the fork settings.

Known baseline gaps, noted on the related stories:

- Catalog's Nx `test` target is `exit 0`; checkout has no unit specs (QA-02, QA-03).
- The e2e suite is Cypress, not Playwright (QA-04).

## Run one story

```bash
scripts/create-issues.sh --apply FEAT-01   # issue in the app fork, baseline SHA filled in
```

1. Add the issue to the GitHub Project *Devin Engineering Evaluation*. Set
   Status to Ready.
2. Start a Devin session with the issue URL. Devin creates `demo/feat-01`
   from the baseline, implements the story, runs the regression commands in
   the issue, and opens an unmerged PR against `demo-baseline-v1`.
3. Verify locally:

   ```bash
   git -C ../retail-store-sample-app fetch origin
   git -C ../retail-store-sample-app switch demo/feat-01
   scripts/up.sh --reset
   scripts/test-all.sh
   ```

4. Copy `RUN_RECORD_TEMPLATE.md` into the issue or a Project note, fill it in,
   and attach `evidence/<run>/summary.md`.
5. Reset before the next story:

   ```bash
   git -C ../retail-store-sample-app switch demo-baseline-v1
   scripts/up.sh --reset
   ```

To work a story yourself instead of through Devin, start with
`scripts/new-story.sh FEAT-01`.

## Story backlog and order

| # | Use case | Stories | Runs on |
|---|---|---|---|
| 1 | Documentation and testing | QA-01 to QA-06 | local |
| 2 | Feature development | FEAT-01 to FEAT-06 | local Compose |
| 3 | Modernization | MOD-01 to MOD-10 | local; MOD-07 and MOD-08 need cloud |
| 4 | CVE remediation | SEC-01 to SEC-05 | local; SEC-05 needs cloud |
| 5 | SRE on-call | SRE-01 to SRE-06 | cloud (EKS workshop) |

### Why documentation and testing go first

Every later story is judged by "existing tests still pass". At the original
baseline those tests have gaps: catalog runs no unit tests, checkout has no unit
specs, and the e2e suite skips search. QA stories close those gaps first, so
feature, modernization and CVE changes are checked against a stronger safety net.

This only works if the QA results are part of the baseline the later stories
start from. Story PRs normally stay unmerged, so QA is the one exception:

1. Run QA-01 to QA-04 (and QA-06 if you want CI) against `demo-baseline-v1`.
2. Review each PR. Merge only the accepted ones into a new branch:

   ```bash
   git -C ../retail-store-sample-app switch -c demo-baseline-v2 demo-baseline-v1
   # merge each accepted QA PR branch, then:
   scripts/test-all.sh --label baseline-v2
   git -C ../retail-store-sample-app push -u origin demo-baseline-v2
   ```

3. Start every later story from `demo-baseline-v2`:
   `BASELINE_BRANCH=demo-baseline-v2 scripts/create-issues.sh --apply FEAT-01`.
   Keep the QA PRs open against v1 as the record of that use case.

Stories labelled `needs-cloud-env` cannot be validated on Docker Desktop. Run
them in the approved EKS test environment (guide section 9).

Before assigning a CVE story, scan the baseline and record the advisory ID,
artifact, installed and fixed versions, and scanner database date in the
issue.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `go: command not found` / `Unable to locate a Java Runtime` | Tools not on PATH. Use these scripts, `mise exec --`, or activate mise in your shell. |
| `ACCESS_REFUSED` (orders) or `Access denied for user 'catalog_user'` | Volumes hold an old password. `scripts/up.sh --reset` |
| `network app_default not found` in e2e | Stack is down. `scripts/up.sh` |
| Nx reports flaky tasks after fixing the toolchain | `yarn nx reset` in the app repo |
| First `ui:build` fails with `NoSuchFileException` under `~/.m2` | Parallel Maven cache race on a fresh machine. Rerun. |
| `App repo not found` | Set `APP_REPO` to your app checkout. |
