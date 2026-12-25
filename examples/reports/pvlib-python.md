# rsverify report: pvlib/pvlib-python

- Tool: rsverify 0.1.0
- Summary: 10 present, 1 need attention, 0 gaps, 2 informational

This report lists evidence about verification and reproducibility practices. It does not certify that the software is correct. Items marked *Needs attention* or *Gap* are prompts for a human reviewer.

| Check | Status | Summary |
| --- | --- | --- |
| Open license | Present | License file found; text matches BSD. |
| Citation and archive metadata | Present | No citation metadata file, but the README gives a recommended citation. |
| Automated tests | Present | 59 test file(s) found (first 8 listed). Presence is not evidence that tests are meaningful. |
| Assertions inside tests | Present | 59 of 59 test file(s) contain a recognizable assertion. |
| Continuous integration | Present | 7 CI configuration file(s); 2 appear to run tests. |
| Coverage measurement | Present | Coverage measurement configured. |
| Reproducible dependencies | Needs attention | Dependencies are declared but no lock file or version pins were found. |
| Recorded computing environment | Present | Container, environment, or runtime specification found. |
| README with usage instructions | Present | README mentions installation and usage or examples. |
| Contribution and review guidance | Present | Contribution or review guidance found. |
| Guidance for AI-assisted contributions | Present | Instructions or policy for AI coding tools found. |
| Change history | Info | No changelog at the repository root. |
| AI provenance in commit history | Info | None of 1 inspected commit(s) declare AI assistance. Absence of a trailer does not mean AI was not used. History is shallow, so only the fetched commits were inspected. |

## Evidence and review questions

### Open license — Present

License file found; text matches BSD.

Evidence:
- `LICENSE`

### Citation and archive metadata — Present

No citation metadata file, but the README gives a recommended citation.

Evidence:
- `README.md`

Review question: Consider adding CITATION.cff so citation tools can read it.

### Automated tests — Present

59 test file(s) found (first 8 listed). Presence is not evidence that tests are meaningful.

Evidence:
- `tests/test__deprecation.py`
- `tests/test_albedo.py`
- `tests/test_atmosphere.py`
- `tests/test_clearsky.py`
- `tests/test_iam.py`
- `tests/test_inverter.py`
- `tests/test_irradiance.py`
- `tests/test_location.py`

Review question: Do the tests check scientific results (known values, conservation, analytic limits), or only that the code runs?

### Assertions inside tests — Present

59 of 59 test file(s) contain a recognizable assertion.

### Continuous integration — Present

7 CI configuration file(s); 2 appear to run tests.

Evidence:
- `.github/workflows/pytest-remote-data.yml`
- `.github/workflows/pytest.yml`

### Coverage measurement — Present

Coverage measurement configured.

Evidence:
- `.coveragerc`
- `.github/workflows/pytest-remote-data.yml`
- `.github/workflows/pytest.yml`
- `codecov.yml`

### Reproducible dependencies — Needs attention

Dependencies are declared but no lock file or version pins were found.

Evidence:
- `ci/requirements-py3.11-min.yml`
- `ci/requirements-py3.11.yml`
- `ci/requirements-py3.12.yml`
- `ci/requirements-py3.13.yml`
- `ci/requirements-py3.14.yml`
- `pyproject.toml`

Review question: Could a rerun months later install different library versions and change results?

### Recorded computing environment — Present

Container, environment, or runtime specification found.

Evidence:
- `ci/requirements-py3.11-min.yml`
- `ci/requirements-py3.11.yml`
- `ci/requirements-py3.12.yml`
- `ci/requirements-py3.13.yml`
- `ci/requirements-py3.14.yml`

### README with usage instructions — Present

README mentions installation and usage or examples.

Evidence:
- `README.md`

### Contribution and review guidance — Present

Contribution or review guidance found.

Evidence:
- `.github/CONTRIBUTING.md`
- `.github/PULL_REQUEST_TEMPLATE.md`

### Guidance for AI-assisted contributions — Present

Instructions or policy for AI coding tools found.

Evidence:
- `AGENTS.md`

### Change history — Info

No changelog at the repository root.

### AI provenance in commit history — Info

None of 1 inspected commit(s) declare AI assistance. Absence of a trailer does not mean AI was not used. History is shallow, so only the fetched commits were inspected.

## Checklist for the reviewer or coding agent

- [ ] Could a rerun months later install different library versions and change results?
