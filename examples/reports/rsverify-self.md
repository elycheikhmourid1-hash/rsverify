# rsverify report: rsverify

- Tool: rsverify 0.1.0
- Summary: 7 present, 1 need attention, 0 gaps, 5 informational

This report lists evidence about verification and reproducibility practices. It does not certify that the software is correct. Items marked *Needs attention* or *Gap* are prompts for a human reviewer.

| Check | Status | Summary |
| --- | --- | --- |
| Open license | Present | License file found; text matches MIT. |
| Citation and archive metadata | Needs attention | No CITATION.cff, .zenodo.json, or codemeta.json found. |
| Automated tests | Present | 1 test file(s) found. Presence is not evidence that tests are meaningful. |
| Assertions inside tests | Present | 1 of 1 test file(s) contain a recognizable assertion. |
| Continuous integration | Present | 1 CI configuration file(s); 1 appear to run tests. |
| Coverage measurement | Info | No coverage configuration found. Coverage is optional and does not measure correctness. |
| Reproducible dependencies | Info | No dependency declaration found. |
| Recorded computing environment | Info | No Dockerfile, environment.yml, or runtime pin found. |
| README with usage instructions | Present | README mentions installation and usage or examples. |
| Contribution and review guidance | Present | Contribution or review guidance found. |
| Guidance for AI-assisted contributions | Present | Instructions or policy for AI coding tools found. |
| Change history | Info | No changelog at the repository root. |
| AI provenance in commit history | Info | Not a git checkout, so commit history was not inspected. |

## Evidence and review questions

### Open license — Present

License file found; text matches MIT.

Evidence:
- `LICENSE`

### Citation and archive metadata — Needs attention

No CITATION.cff, .zenodo.json, or codemeta.json found.

Review question: How should users cite this software, and is a release archived (for example on Zenodo)?

### Automated tests — Present

1 test file(s) found. Presence is not evidence that tests are meaningful.

Evidence:
- `tests/test_audit.py`

Review question: Do the tests check scientific results (known values, conservation, analytic limits), or only that the code runs?

### Assertions inside tests — Present

1 of 1 test file(s) contain a recognizable assertion.

### Continuous integration — Present

1 CI configuration file(s); 1 appear to run tests.

Evidence:
- `.github/workflows/ci.yml`

### Coverage measurement — Info

No coverage configuration found. Coverage is optional and does not measure correctness.

### Reproducible dependencies — Info

No dependency declaration found.

### Recorded computing environment — Info

No Dockerfile, environment.yml, or runtime pin found.

Review question: Is the environment needed to rerun the software recorded anywhere?

### README with usage instructions — Present

README mentions installation and usage or examples.

Evidence:
- `README.md`

### Contribution and review guidance — Present

Contribution or review guidance found.

Evidence:
- `CONTRIBUTING.md`

### Guidance for AI-assisted contributions — Present

Instructions or policy for AI coding tools found.

Evidence:
- `CONTRIBUTING.md (mentions AI)`

### Change history — Info

No changelog at the repository root.

### AI provenance in commit history — Info

Not a git checkout, so commit history was not inspected.

## Checklist for the reviewer or coding agent

- [ ] How should users cite this software, and is a release archived (for example on Zenodo)?
- [ ] Is the environment needed to rerun the software recorded anywhere?
