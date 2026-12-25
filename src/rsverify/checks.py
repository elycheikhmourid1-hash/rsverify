"""Deterministic checks. Every finding carries the file evidence it is based on.

The checks never call a model and never execute code from the audited repository
unless the user passes --run-tests. They report what is present, what is missing,
and what a human reviewer should look at. They do not certify that software is correct.
"""
from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", "__pycache__",
    ".tox", ".nox", ".mypy_cache", ".pytest_cache", "site-packages", "build", "dist",
    ".eggs",
}

STATUS_ORDER = {"gap": 0, "attention": 1, "present": 2, "info": 3}


@dataclass
class Finding:
    check: str
    title: str
    status: str  # present | gap | attention | info
    summary: str
    evidence: list[str] = field(default_factory=list)
    review_question: str = ""

    def to_dict(self) -> dict:
        return {
            "check": self.check,
            "title": self.title,
            "status": self.status,
            "summary": self.summary,
            "evidence": self.evidence,
            "review_question": self.review_question,
        }


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info"))
        for name in sorted(filenames):
            yield Path(dirpath) / name


def rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def read_text(path: Path, limit: int = 400_000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError:
        return ""


def _names_at_root(root: Path) -> dict[str, Path]:
    out = {}
    try:
        for p in root.iterdir():
            out[p.name.lower()] = p
    except OSError:
        pass
    return out


# ---------------------------------------------------------------- license

LICENSE_PATTERNS = [
    ("MIT", r"permission is hereby granted, free of charge"),
    ("BSD", r"redistribution and use in source and binary forms"),
    ("Apache-2.0", r"apache license"),
    ("GPL", r"gnu general public license"),
    ("LGPL", r"gnu lesser general public license"),
    ("MPL-2.0", r"mozilla public license"),
    ("CC0-1.0", r"cc0 1\.0|creative commons.*public domain"),
    ("CC-BY", r"creative commons attribution"),
]


def check_license(root: Path, files: list[Path]) -> Finding:
    candidates = [
        p for p in files
        if p.parent == root and re.match(r"^(licen[cs]e|copying)(\..+)?$", p.name, re.I)
    ]
    if not candidates:
        return Finding(
            "license", "Open license", "gap",
            "No LICENSE or COPYING file at the repository root.",
            review_question="Can others legally reuse this code? Add an OSI-approved license.",
        )
    text = read_text(candidates[0]).lower()
    detected = next((name for name, pat in LICENSE_PATTERNS if re.search(pat, text)), None)
    ev = [rel(root, p) for p in candidates]
    if detected:
        return Finding("license", "Open license", "present",
                       f"License file found; text matches {detected}.", ev)
    return Finding("license", "Open license", "attention",
                   "License file found, but its text did not match a common open-source license.",
                   ev, "Confirm the license is OSI-approved and stated clearly.")


# ---------------------------------------------------------------- citation and archive

def check_citation(root: Path, files: list[Path]) -> Finding:
    hits = []
    for p in files:
        n = p.name.lower()
        depth = len(p.relative_to(root).parts)
        if depth <= 2 and (n in {"citation.cff", "citation", "citation.bib", ".zenodo.json", "codemeta.json"}):
            hits.append(rel(root, p))
    if hits:
        return Finding("citation", "Citation and archive metadata", "present",
                       "Citation or archive metadata found.", hits)
    readme = _readme(root) if root.is_dir() else None
    if readme is not None and re.search(r"^\s*(#+|\*\*|__)\s*(recommended |how to |please )?cit(e|ation|ing)\b|^\s*(recommended citation|how to cite|please cite)\b", read_text(readme), re.I | re.M):
        return Finding("citation", "Citation and archive metadata", "present",
                       "No citation metadata file, but the README gives a recommended citation.",
                       [rel(root, readme)],
                       "Consider adding CITATION.cff so citation tools can read it.")
    return Finding("citation", "Citation and archive metadata", "attention",
                   "No CITATION.cff, .zenodo.json, or codemeta.json found.",
                   review_question="How should users cite this software, and is a release archived (for example on Zenodo)?")


# ---------------------------------------------------------------- tests

TEST_FILE = re.compile(r"^(test_.*|.*_test|.*_tests|tests?)\.(py|r|jl|f90|f|c|cpp|cc|js|ts|m)$", re.I)
TEST_DIRS = {"test", "tests", "testing", "spec"}
HELPER_STEMS = {"utils", "util", "helpers", "helper", "common", "fixtures", "shared"}


def discover_tests(root: Path, files: list[Path]) -> list[Path]:
    found = []
    for p in files:
        parts = [x.lower() for x in p.relative_to(root).parts[:-1]]
        in_test_dir = any(x in TEST_DIRS for x in parts)
        if TEST_FILE.match(p.name) or (in_test_dir and p.suffix.lower() in {".py", ".r", ".jl", ".cpp", ".c", ".f90"} and not p.name.startswith("__")):
            if p.name.lower() in {"__init__.py", "conftest.py"} or "conftest" in p.name.lower():
                continue
            if in_test_dir and not TEST_FILE.match(p.name) and p.stem.lower() in HELPER_STEMS:
                continue
            found.append(p)
    return found


def check_tests(root: Path, files: list[Path]) -> Finding:
    tests = discover_tests(root, files)
    if not tests:
        return Finding("tests", "Automated tests", "gap",
                       "No test files found.",
                       review_question="How is correctness checked today? If AI tools write code here, what independent check exists?")
    shown = [rel(root, p) for p in tests[:8]]
    more = f" (first 8 listed)" if len(tests) > 8 else ""
    return Finding("tests", "Automated tests", "present",
                   f"{len(tests)} test file(s) found{more}. Presence is not evidence that tests are meaningful.",
                   shown,
                   "Do the tests check scientific results (known values, conservation, analytic limits), or only that the code runs?")


ASSERT_PATTERNS = re.compile(
    r"\bassert\w*|\bself\.assert\w*|\bnp\.testing\.assert\w*|\bpytest\.raises\b|"
    r"\bexpect_\w+|\btestthat::expect|@test\b|\bEXPECT_\w+|\bASSERT_\w+"
)


def check_assertions(root: Path, files: list[Path]) -> Finding:
    tests = discover_tests(root, files)
    if not tests:
        return Finding("assertions", "Assertions inside tests", "info",
                       "Skipped: no test files found.")
    with_assert, without = [], []
    for p in tests:
        (with_assert if ASSERT_PATTERNS.search(read_text(p)) else without).append(rel(root, p))
    if without and len(without) > len(with_assert):
        status = "attention"
    elif without:
        status = "info"
    else:
        status = "present"
    summary = f"{len(with_assert)} of {len(tests)} test file(s) contain a recognizable assertion."
    if without:
        verb = "does" if len(without) == 1 else "do"
        summary += f" {len(without)} {verb} not; they may rely on helpers, doctests, or only check that code runs."
    return Finding("assertions", "Assertions inside tests", status, summary,
                   without[:8],
                   "Open the listed files: do they actually assert an expected result?" if without else "")


# ---------------------------------------------------------------- CI

def workflow_files(root: Path) -> list[Path]:
    wf = root / ".github" / "workflows"
    out = []
    if wf.is_dir():
        out += sorted(p for p in wf.iterdir() if p.suffix in {".yml", ".yaml"})
    for name in [".gitlab-ci.yml", ".travis.yml", "azure-pipelines.yml", ".circleci/config.yml", "Jenkinsfile", ".drone.yml"]:
        p = root / name
        if p.is_file():
            out.append(p)
    return out


TEST_COMMAND = re.compile(r"pytest|python -m pytest|tox|nox|unittest|ctest|make test|npm test|cargo test|R CMD check|devtools::test|julia .*test|runtests", re.I)


def check_ci(root: Path, files: list[Path]) -> Finding:
    wfs = workflow_files(root)
    if not wfs:
        return Finding("ci", "Continuous integration", "gap",
                       "No CI configuration found.",
                       review_question="Are tests run automatically on each change, including changes proposed by AI tools?")
    running = [rel(root, p) for p in wfs if TEST_COMMAND.search(read_text(p))]
    ev = [rel(root, p) for p in wfs]
    if running:
        return Finding("ci", "Continuous integration", "present",
                       f"{len(wfs)} CI configuration file(s); {len(running)} appear to run tests.", running)
    return Finding("ci", "Continuous integration", "attention",
                   f"{len(wfs)} CI configuration file(s), but none obviously runs a test command.", ev,
                   "Does CI actually execute the test suite?")


def check_coverage(root: Path, files: list[Path]) -> Finding:
    hits = []
    for p in files:
        n = p.name.lower()
        if n in {".coveragerc", "codecov.yml", "codecov.yaml", ".codecov.yml", "coveralls.yml"}:
            hits.append(rel(root, p))
    for p in workflow_files(root):
        if re.search(r"coverage|codecov", read_text(p), re.I):
            hits.append(rel(root, p))
    hits = sorted(set(hits))
    if hits:
        return Finding("coverage", "Coverage measurement", "present", "Coverage measurement configured.", hits[:8])
    return Finding("coverage", "Coverage measurement", "info",
                   "No coverage configuration found. Coverage is optional and does not measure correctness.")


# ---------------------------------------------------------------- dependencies

PINNED = re.compile(r"==|===|~=")
DEP_LINE = re.compile(r"^\s*[A-Za-z0-9][A-Za-z0-9._-]*\s*(\[.*\])?\s*([<>=!~]=?|$)")


def check_dependencies(root: Path, files: list[Path]) -> Finding:
    locks = [rel(root, p) for p in files if p.name.lower() in {
        "poetry.lock", "uv.lock", "pdm.lock", "pipfile.lock", "conda-lock.yml", "conda-lock.yaml",
        "package-lock.json", "yarn.lock", "cargo.lock", "renv.lock", "manifest.toml", "pixi.lock",
    } and len(p.relative_to(root).parts) <= 2]
    reqs = [p for p in files if re.match(r"^(requirements|environment|conda).*\.(txt|yml|yaml)$", p.name, re.I)
            and len(p.relative_to(root).parts) <= 3]
    pinned_files, unpinned_files = [], []
    for p in reqs:
        lines = [ln for ln in read_text(p).splitlines() if ln.strip() and not ln.strip().startswith(("#", "-"))]
        dep_lines = [ln for ln in lines if DEP_LINE.match(ln)]
        if not dep_lines:
            continue
        pinned = sum(1 for ln in dep_lines if PINNED.search(ln))
        (pinned_files if pinned >= max(1, len(dep_lines) // 2) else unpinned_files).append(rel(root, p))
    pyproject = root / "pyproject.toml"
    declared = False
    if pyproject.is_file():
        m = re.search(r"^\s*dependencies\s*=\s*\[(.*?)\]", read_text(pyproject), re.S | re.M)
        declared = bool(m and any(ch in m.group(1) for ch in (chr(39), chr(34))))
    if locks:
        return Finding("dependencies", "Reproducible dependencies", "present",
                       "Lock file found, so installed versions can be reproduced.", locks)
    if pinned_files:
        return Finding("dependencies", "Reproducible dependencies", "present",
                       "Dependency file pins versions.", pinned_files)
    if unpinned_files or declared or reqs:
        ev = unpinned_files + [rel(root, p) for p in reqs if rel(root, p) not in unpinned_files]
        if declared:
            ev.append("pyproject.toml")
        return Finding("dependencies", "Reproducible dependencies", "attention",
                       "Dependencies are declared but no lock file or version pins were found.",
                       sorted(set(ev)),
                       "Could a rerun months later install different library versions and change results?")
    return Finding("dependencies", "Reproducible dependencies", "info",
                   "No dependency declaration found.")


def check_environment(root: Path, files: list[Path]) -> Finding:
    hits = [rel(root, p) for p in files if p.name.lower() in {
        "dockerfile", "containerfile", "singularity", "singularity.def", "apptainer.def",
        "environment.yml", "environment.yaml", "binder", "runtime.txt", ".python-version",
    } or ".binder" in rel(root, p).lower().split("/")
      or (re.match(r"^(requirements|environment|conda).*\.ya?ml$", p.name, re.I) and "channels:" in read_text(p, 5000))]
    hits = sorted(set(hits))
    if hits:
        return Finding("environment", "Recorded computing environment", "present",
                       "Container, environment, or runtime specification found.", hits[:8])
    return Finding("environment", "Recorded computing environment", "info",
                   "No Dockerfile, environment.yml, or runtime pin found.",
                   review_question="Is the environment needed to rerun the software recorded anywhere?")


# ---------------------------------------------------------------- docs and review process

def _readme(root: Path) -> Path | None:
    for p in root.iterdir():
        if p.is_file() and p.name.lower().startswith("readme"):
            return p
    return None


def check_docs(root: Path, files: list[Path]) -> Finding:
    readme = _readme(root)
    if readme is None:
        return Finding("docs", "README with usage instructions", "gap", "No README found.",
                       review_question="Can a new user tell what this software does and how to run it?")
    text = read_text(readme).lower()
    has_install = bool(re.search(r"install|pip |conda |setup", text))
    has_usage = bool(re.search(r"usage|example|quick ?start|getting started|tutorial", text))
    ev = [rel(root, readme)]
    if has_install and has_usage:
        return Finding("docs", "README with usage instructions", "present",
                       "README mentions installation and usage or examples.", ev)
    missing = [x for x, ok in (("installation", has_install), ("usage or examples", has_usage)) if not ok]
    return Finding("docs", "README with usage instructions", "attention",
                   "README found, but it does not mention " + " or ".join(missing) + ".", ev)


def check_review_process(root: Path, files: list[Path]) -> Finding:
    hits = []
    for p in files:
        r = rel(root, p).lower()
        n = p.name.lower()
        if n.startswith("contributing") or n == "codeowners" or n.startswith("pull_request_template"):
            hits.append(rel(root, p))
        elif r.startswith(".github/contributing"):
            hits.append(rel(root, p))
    hits = sorted(set(hits))
    if hits:
        return Finding("review", "Contribution and review guidance", "present",
                       "Contribution or review guidance found.", hits)
    return Finding("review", "Contribution and review guidance", "attention",
                   "No CONTRIBUTING, CODEOWNERS, or pull request template found.",
                   review_question="Who reviews changes, and what must a contribution include (tests, docs, changelog)?")


AI_FILES = {"agents.md", "claude.md", "gemini.md", ".cursorrules", "copilot-instructions.md", ".windsurfrules", "ai_policy.md", "ai-policy.md"}


def check_ai_guidance(root: Path, files: list[Path]) -> Finding:
    hits = []
    for p in files:
        r = rel(root, p).lower()
        if p.name.lower() in AI_FILES or r == ".github/copilot-instructions.md":
            hits.append(rel(root, p))
    for p in files:
        if p.name.lower().startswith("contributing") and re.search(r"(?<![%\\w])(ai|llm|llms|generative ai|copilot|chatgpt|claude)\b", read_text(p), re.I):
            hits.append(rel(root, p) + " (mentions AI)")
    hits = sorted(set(hits))
    if hits:
        return Finding("ai_guidance", "Guidance for AI-assisted contributions", "present",
                       "Instructions or policy for AI coding tools found.", hits)
    return Finding("ai_guidance", "Guidance for AI-assisted contributions", "info",
                   "No AGENTS.md, copilot instructions, or AI policy found. Many projects do not have one yet.",
                   review_question="If contributors use AI coding tools, should the project say how generated changes must be tested and disclosed?")


def check_changelog(root: Path, files: list[Path]) -> Finding:
    hits = [rel(root, p) for p in files if p.parent == root and re.match(r"^(change ?log|history|news|releases)(\..+)?$", p.name, re.I)]
    if hits:
        return Finding("changelog", "Change history", "present", "Changelog found.", hits)
    return Finding("changelog", "Change history", "info", "No changelog at the repository root.")


# ---------------------------------------------------------------- provenance in git history

AI_TRAILER = re.compile(r"co-authored-by:.*(copilot|claude|chatgpt|openai|cursor|gemini|devin|aider|codex)|generated (with|by) (claude|copilot|chatgpt|cursor|codex|aider)", re.I)


def check_provenance(root: Path) -> Finding:
    if not (root / ".git").exists():
        return Finding("provenance", "AI provenance in commit history", "info",
                       "Not a git checkout, so commit history was not inspected.")
    try:
        out = subprocess.run(["git", "-C", str(root), "log", "--format=%H%x1f%B%x1e", "-n", "2000"],
                             capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return Finding("provenance", "AI provenance in commit history", "info", f"git log failed: {exc}")
    if out.returncode != 0:
        return Finding("provenance", "AI provenance in commit history", "info", "git log failed.")
    commits = [c for c in out.stdout.split("\x1e") if c.strip()]
    marked = []
    for c in commits:
        sha, _, body = c.strip().partition("\x1f")
        if AI_TRAILER.search(body):
            marked.append(sha[:10])
    shallow = (root / ".git" / "shallow").exists()
    note = " History is shallow, so only the fetched commits were inspected." if shallow else ""
    if marked:
        return Finding("provenance", "AI provenance in commit history", "info",
                       f"{len(marked)} of {len(commits)} inspected commit(s) carry an AI co-author or generation trailer.{note}",
                       marked[:10],
                       "For AI-assisted commits, is the reasoning and the verification recorded?")
    return Finding("provenance", "AI provenance in commit history", "info",
                   f"None of {len(commits)} inspected commit(s) declare AI assistance. Absence of a trailer does not mean AI was not used.{note}")


# ---------------------------------------------------------------- optional test run

def run_tests(root: Path, timeout: int = 600) -> Finding:
    tests = discover_tests(root, list(iter_files(root)))
    if not any(p.suffix == ".py" for p in tests):
        return Finding("test_run", "Test suite execution", "info", "No Python tests found; execution skipped.")
    try:
        proc = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                              cwd=root, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return Finding("test_run", "Test suite execution", "attention", f"pytest timed out after {timeout}s.")
    except OSError as exc:
        return Finding("test_run", "Test suite execution", "info", f"Could not start pytest: {exc}")
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-5:]
    status = "present" if proc.returncode == 0 else "attention"
    summary = f"pytest exited with code {proc.returncode} in the current environment."
    if proc.returncode != 0:
        summary += " A failure here can mean missing dependencies rather than a defect."
    return Finding("test_run", "Test suite execution", status, summary, tail,
                   "Re-run in the project's documented environment before drawing conclusions.")


ALL_CHECKS = [
    check_license, check_citation, check_tests, check_assertions, check_ci, check_coverage,
    check_dependencies, check_environment, check_docs, check_review_process, check_ai_guidance,
    check_changelog,
]


def audit(root: Path, execute_tests: bool = False) -> list[Finding]:
    root = root.resolve()
    files = list(iter_files(root))
    findings = [fn(root, files) for fn in ALL_CHECKS]
    findings.append(check_provenance(root))
    if execute_tests:
        findings.append(run_tests(root))
    return findings
