#!/usr/bin/env python3
"""Add or refresh the "Environment tests" section of story files.

The section lists the env-tests folders for the components a story touches,
using the same tests-map.txt the app's Torque workflow uses, so the story says
exactly which UI and API tests gate it.

  story-env-tests.py                 refresh every story under issues/
  story-env-tests.py FILE [FILE...]  refresh only these
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TESTS = ROOT / "env-tests"
LOCAL_URL = {
    "retail-store-sample-app": "http://localhost:8888",
    "opentelemetry-demo": "http://localhost:8080",
    "microservices-demo": "http://localhost:8090",
}
START = "## Environment tests"


def components_of(story: str, repo: str) -> list[str]:
    """Components named in the story's Technology line that have tests in this repo."""
    m = re.search(r"\*\*Technology:\*\*(.*)", story)
    explicit = re.search(r"<!-- env-tests: ([^>]*) -->", story)
    if explicit:
        return [c.strip() for c in explicit.group(1).split(",") if c.strip()]
    known = {p.name for p in (TESTS / repo).iterdir() if p.is_dir() and not p.name.startswith("_")}
    known |= set(mapping(repo))
    names = re.findall(r"[A-Za-z][\w-]*", m.group(1)) if m else []
    found = [n for n in names if n in known]
    return sorted(set(found)) or ["all"]


def mapping(repo: str) -> dict[str, list[str]]:
    result = {}
    path = TESTS / repo / "tests-map.txt"
    if path.exists():
        for line in path.read_text().splitlines():
            if ":" in line and not line.startswith("#"):
                key, value = line.split(":", 1)
                result[key.strip()] = value.split()
    return result


def folders_for(components: list[str], repo: str) -> list[str]:
    if components == ["all"]:
        return ["all folders"]
    m = mapping(repo)
    folders = {"_smoke"}
    for c in components:
        folders.update(m.get(c, [c]))
    return sorted(folders)


def section(repo: str, components: list[str]) -> str:
    comps = ",".join(components)
    folders = ", ".join(f"`{f}`" for f in folders_for(components, repo))
    return f"""{START}

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/{repo}`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/{repo})
for the components this story changes ({comps}): {folders}. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo {repo} --url {LOCAL_URL.get(repo, "http://localhost:8080")} --components {comps}
```

"""


REGRESSION_MARK = "# Environment tests (devin-ai-demos/env-tests)"


def with_regression_run(text: str, repo: str, components: list[str]) -> str:
    """Make the story's Regression commands block also run the env-tests."""
    m = re.search(r"(Regression commands[^\n]*\n\n```bash\n)(.*?)(```)", text, re.S)
    if not m:
        return text
    body = m.group(2)
    if REGRESSION_MARK in body:
        body = body[: body.index(REGRESSION_MARK)]
    run = (
        f"{REGRESSION_MARK}, with the stack up:\n"
        "[ -d ../devin-ai-demos ] || git clone https://github.com/knadendla/devin-ai-demos ../devin-ai-demos\n"
        "(cd ../devin-ai-demos/env-tests && npm ci && npx playwright install chromium \\\n"
        f"  && ./run.sh --repo {repo} --url {LOCAL_URL.get(repo, 'http://localhost:8080')} --components {','.join(components)})\n"
    )
    text = text[: m.start(2)] + body + run + text[m.end(2):]
    return text.replace(
        "Paste the results into the PR.",
        "Paste the results, including the env-tests summary table, into the PR.",
    )


def refresh(path: pathlib.Path) -> bool:
    text = path.read_text()
    repo = path.parent.name
    if not (TESTS / repo).is_dir():
        return False
    components = components_of(text, repo)
    text = with_regression_run(text, repo, components)
    new = section(repo, components)
    original = path.read_text()
    if START in text:
        text2 = re.sub(re.escape(START) + r".*?(?=^## |\Z)", new, text, count=1, flags=re.S | re.M)
    elif "## Instructions" in text:
        text2 = text.replace("## Instructions", new + "## Instructions", 1)
    else:
        text2 = text.rstrip("\n") + "\n\n" + new
    if text2 != original:
        path.write_text(text2)
        return True
    return False


def main() -> None:
    files = [pathlib.Path(a) for a in sys.argv[1:]] or sorted(ROOT.glob("issues/*/*/*.md"))
    changed = [f for f in files if refresh(f)]
    print(f"updated {len(changed)} of {len(files)} stories")


if __name__ == "__main__":
    main()
