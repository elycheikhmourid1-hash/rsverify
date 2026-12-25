# rsverify report: bids-standard/pybids

- Tool: rsverify 0.1.0
- Summary: 10 present, 0 need attention, 0 gaps, 3 informational

This report lists evidence about verification and reproducibility practices. It does not certify that the software is correct. Items marked *Needs attention* or *Gap* are prompts for a human reviewer.

| Check | Status | Summary |
| --- | --- | --- |
| Open license | Present | License file found; text matches MIT. |
| Citation and archive metadata | Present | Citation or archive metadata found. |
| Automated tests | Present | 29 test file(s) found (first 8 listed). Presence is not evidence that tests are meaningful. |
| Assertions inside tests | Present | 29 of 29 test file(s) contain a recognizable assertion. |
| Continuous integration | Present | 5 CI configuration file(s); 3 appear to run tests. |
| Coverage measurement | Present | Coverage measurement configured. |
| Reproducible dependencies | Present | Lock file found, so installed versions can be reproduced. |
| Recorded computing environment | Info | No Dockerfile, environment.yml, or runtime pin found. |
| README with usage instructions | Present | README mentions installation and usage or examples. |
| Contribution and review guidance | Present | Contribution or review guidance found. |
| Guidance for AI-assisted contributions | Info | No AGENTS.md, copilot instructions, or AI policy found. Many projects do not have one yet. |
| Change history | Present | Changelog found. |
| AI provenance in commit history | Info | None of 1 inspected commit(s) declare AI assistance. Absence of a trailer does not mean AI was not used. History is shallow, so only the fetched commits were inspected. |

## Evidence and review questions

### Open license — Present

License file found; text matches MIT.

Evidence:
- `LICENSE`

### Citation and archive metadata — Present

Citation or archive metadata found.

Evidence:
- `.zenodo.json`

### Automated tests — Present

29 test file(s) found (first 8 listed). Presence is not evidence that tests are meaningful.

Evidence:
- `src/bids/layout/tests/test_db.py`
- `src/bids/layout/tests/test_layout.py`
- `src/bids/layout/tests/test_layout_on_examples.py`
- `src/bids/layout/tests/test_models.py`
- `src/bids/layout/tests/test_path_building.py`
- `src/bids/layout/tests/test_remote_bids.py`
- `src/bids/layout/tests/test_rootpath.py`
- `src/bids/layout/tests/test_schema_config.py`

Review question: Do the tests check scientific results (known values, conservation, analytic limits), or only that the code runs?

### Assertions inside tests — Present

29 of 29 test file(s) contain a recognizable assertion.

### Continuous integration — Present

5 CI configuration file(s); 3 appear to run tests.

Evidence:
- `.github/workflows/build-test-deploy.yml`
- `.github/workflows/docs.yml`
- `.github/workflows/prerelease.yml`

### Coverage measurement — Present

Coverage measurement configured.

Evidence:
- `.github/workflows/build-test-deploy.yml`
- `.github/workflows/prerelease.yml`
- `codecov.yml`

### Reproducible dependencies — Present

Lock file found, so installed versions can be reproduced.

Evidence:
- `uv.lock`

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

### Guidance for AI-assisted contributions — Info

No AGENTS.md, copilot instructions, or AI policy found. Many projects do not have one yet.

Review question: If contributors use AI coding tools, should the project say how generated changes must be tested and disclosed?

### Change history — Present

Changelog found.

Evidence:
- `CHANGELOG.rst`

### AI provenance in commit history — Info

None of 1 inspected commit(s) declare AI assistance. Absence of a trailer does not mean AI was not used. History is shallow, so only the fetched commits were inspected.

## Checklist for the reviewer or coding agent

- [ ] Is the environment needed to rerun the software recorded anywhere?
- [ ] If contributors use AI coding tools, should the project say how generated changes must be tested and disclosed?
