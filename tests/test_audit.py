import json
from pathlib import Path

from rsverify.checks import audit
from rsverify.cli import main


def make_repo(tmp_path: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return tmp_path


def by_check(findings):
    return {f.check: f for f in findings}


def test_empty_directory_reports_gaps(tmp_path):
    f = by_check(audit(tmp_path))
    assert f["license"].status == "gap"
    assert f["tests"].status == "gap"
    assert f["ci"].status == "gap"
    assert f["docs"].status == "gap"


def test_well_equipped_repository(tmp_path):
    repo = make_repo(tmp_path, {
        "LICENSE": "Permission is hereby granted, free of charge, to any person",
        "CITATION.cff": "cff-version: 1.2.0\n",
        "README.md": "# Tool\n\n## Installation\npip install tool\n\n## Usage\nexample\n",
        "CONTRIBUTING.md": "Please add tests.\n",
        "CHANGELOG.md": "# Changes\n",
        "uv.lock": "",
        "tests/test_model.py": "def test_x():\n    assert 1 == 1\n",
        ".github/workflows/ci.yml": "jobs:\n  t:\n    steps:\n      - run: pytest\n",
    })
    f = by_check(audit(repo))
    for key in ["license", "citation", "tests", "assertions", "ci", "dependencies", "docs", "review", "changelog"]:
        assert f[key].status == "present", key
    assert "MIT" in f["license"].summary


def test_numpy_style_assertions_are_recognized(tmp_path):
    repo = make_repo(tmp_path, {
        "tests/test_a.py": "from numpy.testing import assert_allclose\n\ndef test_a():\n    assert_allclose(1, 1)\n",
    })
    f = by_check(audit(repo))
    assert f["assertions"].status == "present"


def test_helper_modules_in_test_dirs_are_not_counted(tmp_path):
    repo = make_repo(tmp_path, {
        "tests/utils.py": "def helper():\n    return 1\n",
        "tests/test_a.py": "def test_a():\n    assert True\n",
        "tests/conftest.py": "",
    })
    f = by_check(audit(repo))
    assert f["tests"].summary.startswith("1 test file(s)")


def test_git_format_placeholder_is_not_ai_guidance(tmp_path):
    repo = make_repo(tmp_path, {
        "CONTRIBUTING.md": "git log --pretty=format:'# %ai - %ae - %s'\n",
    })
    f = by_check(audit(repo))
    assert f["ai_guidance"].status == "info"


def test_agents_file_counts_as_ai_guidance(tmp_path):
    repo = make_repo(tmp_path, {"AGENTS.md": "Instructions for AI coding agents.\n"})
    f = by_check(audit(repo))
    assert f["ai_guidance"].status == "present"
    assert f["ai_guidance"].evidence == ["AGENTS.md"]


def test_readme_citation_counts(tmp_path):
    repo = make_repo(tmp_path, {"README.md": "# Lib\n\n**Recommended citation**\n\nSomeone (2020).\n"})
    f = by_check(audit(repo))
    assert f["citation"].status == "present"


def test_unpinned_dependencies_need_attention(tmp_path):
    repo = make_repo(tmp_path, {"requirements.txt": "numpy\npandas\nscipy\n"})
    f = by_check(audit(repo))
    assert f["dependencies"].status == "attention"


def test_cli_json_and_markdown(tmp_path, capsys):
    repo = make_repo(tmp_path, {"README.md": "# x\n"})
    assert main([str(repo), "--format", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["tool"] == "rsverify"
    assert data["summary"]["gap"] >= 1
    out = tmp_path / "report.md"
    assert main([str(repo), "--output", str(out)]) == 0
    text = out.read_text()
    assert text.startswith("# rsverify report")
    assert "\\" + chr(96) not in text


def test_fail_on_gap_exit_code(tmp_path):
    assert main([str(tmp_path), "--fail-on-gap"]) == 2


def test_missing_path(tmp_path):
    assert main([str(tmp_path / "nope")]) == 1


def test_citation_heading_in_readme_counts(tmp_path):
    repo = make_repo(tmp_path, {"README.md": "# Lib\n\n## Citation\n\nSomeone (2020).\n"})
    assert by_check(audit(repo))["citation"].status == "present"


def test_passing_mention_of_citation_metadata_is_not_a_citation(tmp_path):
    repo = make_repo(tmp_path, {"README.md": "# Tool\n\nChecks citation metadata files.\n"})
    assert by_check(audit(repo))["citation"].status == "attention"
