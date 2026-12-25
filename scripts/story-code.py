#!/usr/bin/env python3
"""Add or refresh the "Code to change" section of the hand-written stories.

Each entry lists the files and folders a story is expected to touch, as paths
from the app repo root with links to the baseline branch. Every path is checked
against the local checkout of the app before anything is written. Generated
CVE stories get their own section from cve-stories.py.

  story-code.py          refresh every story listed below
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
START = "## Code to change"
BRANCH = "demo-baseline-v1"
REPORTS = "https://github.com/knadendla/devin-ai-demos/blob/main/issues/4-cve-remediation/retail-store-sample-app/reports"

CART = "src/cart/src/main/java/com/amazon/sample/carts"
CART_TEST = "src/cart/src/test/java/com/amazon/sample/carts"
UI = "src/ui/src/main/java/com/amazon/sample/ui"
UI_TPL = "src/ui/src/main/resources/templates"
ORDERS = "src/orders/src/main/java/com/amazon/sample/orders"
SERVICES = "cart, catalog, checkout, orders, ui"

# story -> list of (path, why). Paths are relative to the app repo root; folders end with "/".
CODE = {
    "retail-store-sample-app": {
        "QA-01": [
            ("src/catalog/openapi.yml", "the API contract to document against"),
            ("src/catalog/main.go", "route definitions (/catalog/...)"),
            ("src/catalog/controller/controller.go", "handlers: parameters, responses and error codes"),
            ("src/catalog/model/products.go", "response fields"),
            ("src/catalog/README.md", "where the endpoint documentation goes"),
        ],
        "QA-02": [
            (f"{CART_TEST}/web/CartsControllerTests.java", "add the uncovered validation cases here"),
            (f"{CART_TEST}/services/AbstractServiceTests.java", "service-level cases shared by both cart backends"),
            (f"{CART}/web/CartsController.java", "behaviour under test (read only)"),
            (f"{CART}/services/CartService.java", "service contract under test (read only)"),
        ],
        "QA-03": [
            ("src/catalog/test/", "add the database integration tests here"),
            ("src/catalog/repository/repository.go", "queries under test"),
            ("src/catalog/repository/data.go", "seed data; build isolated fixtures instead of relying on it"),
            ("src/catalog/project.json", "test:integration target"),
        ],
        "QA-04": [
            ("src/e2e/cypress/e2e/", "journeys (Cypress option)"),
            ("src/e2e/cypress/pages/", "page objects"),
            ("src/e2e/cypress.config.js", "configurable base URL"),
            ("src/e2e/scripts/run-docker.sh", "how CI and the stories run e2e"),
        ],
        "QA-05": [
            ("README.md", "entry point; link the guide"),
            ("DEVELOPER_GUIDE.md", "local setup"),
            ("docs/", "platform guide location"),
            ("src/app/docker-compose.yml", "the Compose stack being documented"),
            ("terraform/", "deployment paths (eks, ecs, apprunner)"),
        ],
        "QA-06": [
            (".github/workflows/pr.yaml", "PR build and test workflow"),
            (".github/workflows/e2e-test.yml", "e2e workflow"),
            (".github/workflows/torque-ephemeral.yaml", "environment tests per PR"),
            (".github/actions/setup-env/", "shared toolchain setup"),
        ],
        "FEAT-01": [
            (f"{CART}/web/CartsController.java", "reject adds and updates above 10 units"),
            (f"{CART}/services/CartService.java", "where the limit rule belongs"),
            (f"{CART}/services/InMemoryCartService.java", "in-memory backend"),
            (f"{CART}/services/DynamoDBCartService.java", "DynamoDB backend"),
            (f"{CART_TEST}/web/CartsControllerTests.java", "tests for the limit"),
            (f"{UI}/web/CartController.java", "surface the API error to the shopper"),
            (f"{UI}/services/carts/KiotaCartsService.java", "UI client call that receives the error"),
            (f"{UI_TPL}/cart.html", "show the validation message"),
            (f"{UI_TPL}/detail.html", "add-to-cart form on the product page"),
        ],
        "FEAT-02": [
            ("src/catalog/main.go", "route for /catalog/products"),
            ("src/catalog/controller/controller.go", "read minPrice and maxPrice"),
            ("src/catalog/repository/repository.go", "filter the query"),
            ("src/catalog/openapi.yml", "document the new parameters"),
            ("src/catalog/test/", "tests for the filter"),
            (f"{UI}/client/catalog/", "generated catalog client (regenerate from openapi.yml)"),
            (f"{UI}/services/catalog/KiotaCatalogService.java", "pass the filter through"),
            (f"{UI}/web/CatalogController.java", "read the filter inputs"),
            (f"{UI_TPL}/catalog.html", "price filter inputs"),
        ],
        "FEAT-03": [
            (f"{UI_TPL}/cart.html", "show shipping and total under the subtotal"),
            (f"{UI}/web/CartController.java", "compute or fetch shipping for the cart page"),
            (f"{UI}/web/payload/Cart.java", "cart view model"),
            ("src/checkout/src/checkout/shipping/MockShippingService.ts", "where shipping costs are defined today (reference)"),
        ],
        "FEAT-04": [
            (f"{CART}/services/CartService.java", "where the distinct-product limit belongs"),
            (f"{CART}/services/InMemoryCartService.java", "in-memory backend"),
            (f"{CART}/services/DynamoDBCartService.java", "DynamoDB backend"),
            (f"{CART}/web/CartsController.java", "return the validation error"),
            ("src/cart/src/main/resources/application.yml", "the configurable limit property"),
            ("src/cart/chart/values.yaml", "expose the setting in Helm"),
            ("src/cart/chart/templates/configmap.yaml", "pass it to the container"),
        ],
        "FEAT-05": [
            (f"{ORDERS}/web/OrderController.java", "reject invalid requests"),
            (f"{ORDERS}/web/payload/", "request payload to validate"),
            (f"{ORDERS}/services/OrderService.java", "service rules"),
            ("src/orders/src/test/", "tests for each rejection"),
        ],
        "FEAT-06": [
            ("src/ui/src/main/resources/application.yml", "the new feature flag"),
            (f"{UI}/config/", "flag property binding"),
            (f"{UI_TPL}/fragments/product_card.html", "badges on product cards (home and catalog)"),
            (f"{UI_TPL}/detail.html", "badges on the product detail page"),
            (f"{UI}/web/CatalogController.java", "expose the flag to the templates"),
            ("src/ui/chart/values.yaml", "flag in Helm"),
        ],
        "MOD-01": [
            ("src/catalog/", "the Go service to port"),
            ("src/catalog/openapi.yml", "the contract to preserve"),
            ("src/catalog/Dockerfile", "build for the Rust binary"),
            ("src/catalog/project.json", "Nx build, test and lint targets"),
            ("src/catalog/chart/", "health probes must keep working"),
        ],
        "MOD-02": [
            (f"src/{s}/Dockerfile", "base image (Amazon Linux 2023 today)") for s in SERVICES.split(", ")
        ],
        "MOD-03": [
            ("src/cart/pom.xml", "java.version"),
            ("src/cart/Dockerfile", "JDK and JRE packages in the build and runtime images"),
            (".mise.toml", "local and Devin toolchain version"),
            (".github/actions/setup-env/", "CI toolchain version"),
        ],
        "MOD-04": [
            ("src/cart/pom.xml", "spring-boot-starter-parent and dependency versions"),
            ("src/cart/src/main/resources/application.yml", "deprecated configuration keys"),
            ("src/cart/src/test/", "tests that must still pass"),
        ],
        "MOD-05": [
            ("src/checkout/Dockerfile", "node base image of the build stage"),
            ("src/checkout/package.json", "engines and dependency versions"),
            ("src/checkout/yarn.lock", "lockfile"),
            (".mise.toml", "local and Devin Node version"),
        ],
        "MOD-06": [
            (f"src/{s}/Dockerfile", "candidate for the multi-stage build") for s in SERVICES.split(", ")
        ],
        "MOD-07": [
            (f"src/{s}/chart/values.yaml", "probes and resource requests/limits") for s in SERVICES.split(", ")
        ] + [("src/cart/chart/templates/deployment.yaml", "how probes and resources are rendered (same in each chart)")],
        "MOD-08": [
            ("terraform/lib/", "shared modules and provider versions"),
            ("terraform/eks/default/main.tf", "EKS deployment entry point"),
        ],
        "MOD-09": [
            (".github/workflows/pr.yaml", "PR build and test workflow"),
            (".github/actions/setup-env/", "shared setup"),
            ("src/cart/project.json", "a service's Nx targets (pick the one service)"),
        ],
        "MOD-10": [
            ("src/cart/src/main/resources/application.yml", "Java service telemetry settings (cart; same for orders and ui)"),
            ("src/catalog/main.go", "Go service OpenTelemetry setup"),
            ("src/app/otel-collector-config.yml", "collector pipeline for local tracing"),
            ("src/app/docker-compose.tracing.yml", "local tracing stack"),
        ],
        "SEC-01": [
            ("src/cart/pom.xml", "bump the vulnerable dependency"),
            (f"{REPORTS}/cart/report.md", "current cart findings (CVE scan)"),
        ],
        "SEC-02": [
            (f"src/{s}/Dockerfile", "base image and OS packages") for s in SERVICES.split(", ")
        ] + [(f"{REPORTS}/", "per-service findings (CVE scan)")],
        "SEC-03": [
            ("src/checkout/package.json", "bump the vulnerable dependency"),
            ("src/checkout/yarn.lock", "update the lockfile"),
            (f"{REPORTS}/checkout/report.md", "current checkout findings (CVE scan)"),
        ],
        "SEC-04": [
            ("src/catalog/go.mod", "bump the vulnerable module"),
            ("src/catalog/go.sum", "update the checksums"),
            (f"{REPORTS}/catalog/report.md", "current catalog findings (CVE scan)"),
        ],
        "SEC-05": [
            ("terraform/lib/", "shared modules"),
            ("terraform/eks/default/", "EKS deployment"),
        ],
        "SRE-01": [
            ("src/catalog/config/", "database connection settings"),
            ("src/catalog/repository/repository.go", "connection handling"),
            ("src/catalog/chart/values.yaml", "database endpoint, credentials and probes"),
        ],
        "SRE-02": [
            ("src/cart/chart/values.yaml", "probes and resources"),
            ("src/cart/chart/templates/deployment.yaml", "rendered pod spec"),
            ("src/cart/src/main/resources/application.yml", "app settings and health endpoints"),
            (f"{CART}/chaos/", "fault injection used to reproduce"),
        ],
        "SRE-03": [
            ("src/ui/chart/values.yaml", "resources and autoscaling (repeat for the affected service)"),
            ("src/ui/chart/templates/hpa.yaml", "autoscaler"),
            (f"{CART}/chaos/", "latency injection (each service has a chaos package)"),
        ],
        "SRE-04": [
            ("src/cart/chart/values.yaml", "memory requests and limits (repeat for the affected service)"),
            ("src/cart/Dockerfile", "JVM settings for Java services"),
        ],
        "SRE-05": [
            ("src/ui/chart/templates/deployment.yaml", "rollout strategy and probes (repeat for the affected service)"),
            ("src/ui/chart/values.yaml", "image tag and probe settings"),
        ],
        "SRE-06": [
            (f"{UI}/config/EndpointProperties.java", "how the UI finds each backend"),
            ("src/ui/chart/values.yaml", "endpoint settings in Helm"),
            ("src/cart/chart/templates/service.yaml", "service ports (same in each chart)"),
        ],
    },
}


def link(repo: str, path: str) -> str:
    if path.startswith("http"):
        return f"[{path.split('/issues/')[-1]}]({path})"
    kind = "tree" if path.endswith("/") else "blob"
    return f"[`{path}`](https://github.com/knadendla/{repo}/{kind}/{BRANCH}/{path.rstrip('/')})"


def section(repo: str, entries: list[tuple[str, str]]) -> str:
    rows = "\n".join(f"- {link(repo, p)}: {why}" for p, why in entries)
    return f"{START}\n\nStart from these files in `{repo}` (paths from the repository root):\n\n{rows}\n\n"


def main() -> None:
    missing = []
    for repo, stories in CODE.items():
        checkout = ROOT.parent / repo
        for entries in stories.values():
            for path, _ in entries:
                if not path.startswith("http") and not (checkout / path).exists():
                    missing.append(f"{repo}: {path}")
    if missing:
        sys.exit("paths not found in the app checkout:\n  " + "\n  ".join(missing))

    updated = 0
    for repo, stories in CODE.items():
        for story_id, entries in stories.items():
            files = list(ROOT.glob(f"issues/*/{repo}/{story_id}.md"))
            if not files:
                sys.exit(f"no story file for {story_id}")
            path = files[0]
            text = path.read_text()
            new = section(repo, entries)
            if START in text:
                text2 = re.sub(re.escape(START) + r".*?(?=^## |\Z)", new, text, count=1, flags=re.S | re.M)
            else:
                anchor = "## Environment tests" if "## Environment tests" in text else "## Instructions"
                text2 = text.replace(anchor, new + anchor, 1)
            if text2 != text:
                path.write_text(text2)
                updated += 1
    print(f"updated {updated} stories")


if __name__ == "__main__":
    main()
