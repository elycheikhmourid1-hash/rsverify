"""Render audit findings as Markdown or JSON."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .checks import Finding

LABEL = {
    "present": "Present",
    "gap": "Gap",
    "attention": "Needs attention",
    "info": "Info",
}


def summarize(findings: list[Finding]) -> dict[str, int]:
    counts = {k: 0 for k in LABEL}
    for f in findings:
        counts[f.status] = counts.get(f.status, 0) + 1
    return counts


def to_json(root: Path, findings: list[Finding]) -> str:
    payload = {
        "tool": "rsverify",
        "version": __version__,
        "repository": str(root),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "summary": summarize(findings),
        "findings": [f.to_dict() for f in findings],
        "note": "rsverify reports evidence about verification practices. It does not certify correctness.",
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def to_markdown(root: Path, findings: list[Finding], name: str | None = None) -> str:
    counts = summarize(findings)
    lines = [
        f"# rsverify report: {name or root.name}",
        "",
        f"- Tool: rsverify {__version__}",
        f"- Summary: {counts['present']} present, {counts['attention']} need attention, "
        f"{counts['gap']} gaps, {counts['info']} informational",
        "",
        "This report lists evidence about verification and reproducibility practices. "
        "It does not certify that the software is correct. Items marked *Needs attention* or *Gap* "
        "are prompts for a human reviewer.",
        "",
        "| Check | Status | Summary |",
        "| --- | --- | --- |",
    ]
    for f in findings:
        lines.append(f"| {_cell(f.title)} | {LABEL[f.status]} | {_cell(f.summary)} |")
    lines += ["", "## Evidence and review questions", ""]
    for f in findings:
        lines.append(f"### {f.title} — {LABEL[f.status]}")
        lines.append("")
        lines.append(f.summary)
        if f.evidence:
            lines.append("")
            lines.append("Evidence:")
            for e in f.evidence:
                lines.append(f"- `{e}`")
        if f.review_question:
            lines.append("")
            lines.append(f"Review question: {f.review_question}")
        lines.append("")
    questions = [f for f in findings if f.review_question and f.status in {"gap", "attention", "info"}]
    lines += ["## Checklist for the reviewer or coding agent", ""]
    if questions:
        for f in questions:
            lines.append(f"- [ ] {f.review_question}")
    else:
        lines.append("- [ ] Spot-check that the tests assert scientific results, not only that the code runs.")
    lines.append("")
    return "\n".join(lines)
