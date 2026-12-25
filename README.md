# rsverify

Evidence-backed audit of verification and reproducibility practices in research software repositories.

rsverify is a small, deterministic command-line tool and GitHub Action. It inspects a repository and reports, with file-level evidence, whether the practices that let other people check research software are in place: an open license, citation metadata, automated tests, continuous integration, pinned or locked dependencies, a recorded environment, usage documentation, review guidance, and instructions for AI coding agents.

It is a review scaffold, not a certifier. A "Present" result means the artifact exists. It does not mean the tests are meaningful or the science is correct. Every report ends with a short checklist of questions for a human reviewer or for a coding agent working under human review.

The checks do not call a language model. They are cheap, repeatable, and inspectable, so a reviewer can see exactly why each finding was made.

## Status

Prototype, version 0.1.0. Built in December 2026 as the starting point for a proposed six-month project. See [examples/reports](examples/reports) for audits of two public research libraries.

## Install

```bash
python -m pip install .
```

Python 3.10 or newer. The command-line tool has no runtime dependencies.

## Usage

```bash
rsverify path/to/repository
rsverify path/to/repository --format json --output report.json
rsverify path/to/repository --name owner/repo --output report.md
```

Options:

- `--format markdown|json` (default: markdown)
- `--output FILE` write the report to a file
- `--name NAME` display name in the report
- `--fail-on-gap` exit with status 2 if any check is a gap
- `--run-tests` also run the repository's Python tests with pytest. This executes code from the audited repository, so use it only on repositories you trust or inside an isolated environment.

## GitHub Action

```yaml
- uses: actions/checkout@v4
- uses: elycheikhmourid1-hash/rsverify@v0.1.0
  with:
    path: "."
    output: rsverify-report.md
```

The action writes the report to the job summary and uploads it as an artifact.

## What is checked

| Check | What counts as evidence |
| --- | --- |
| Open license | LICENSE or COPYING at the root, matched against common open-source license texts |
| Citation and archive metadata | CITATION.cff, .zenodo.json, codemeta.json, or a recommended citation in the README |
| Automated tests | Test files, by name or by location in a test directory |
| Assertions inside tests | Whether test files contain recognizable assertions |
| Continuous integration | CI configuration, and whether it appears to run tests |
| Coverage measurement | Coverage configuration (informational) |
| Reproducible dependencies | Lock files or pinned versions |
| Recorded computing environment | Dockerfile, conda environment files, runtime pins |
| README | Installation and usage instructions |
| Review guidance | CONTRIBUTING, CODEOWNERS, pull request template |
| AI contribution guidance | AGENTS.md, CLAUDE.md, copilot instructions, or AI mentions in CONTRIBUTING |
| Change history | Changelog at the root (informational) |
| AI provenance | Commit trailers that declare AI assistance (informational) |

## Limitations

- Heuristics can be wrong. The reports in `examples/reports` were checked by hand against the repositories, and known false positives found that way were fixed, but others may remain.
- The tool looks at repository structure and text. It does not judge whether a test checks the right scientific result.
- Language coverage is best for Python repositories. Other languages are detected only partially.
- Commit history inspection only sees the commits that were fetched.

## License

MIT. See [LICENSE](LICENSE).
