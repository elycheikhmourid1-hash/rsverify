# Sources of the example reports

Reports were generated on December 24, 2026 with rsverify 0.1.0 from shallow clones made the same day.

| Report | Repository | Commit audited | Commit date |
| --- | --- | --- | --- |
| pybids.md, pybids.json | https://github.com/bids-standard/pybids | 39656a88c4cb4f43052d46324305735eef47c20a | 2026-11-12 |
| pvlib-python.md, pvlib-python.json | https://github.com/pvlib/pvlib-python | a04ca7e83e2cf5608b98b07dae06aac8d954b510 | 2026-12-24 |
| rsverify-self.md | this repository | local working copy at the time of the audit | 2026-12-24 |

The audited repositories were not modified, and no issue, pull request, or message was sent to their maintainers.

## Manual review of the first run

The first run produced findings that did not hold up when the files were opened:

- pybids: "Guidance for AI-assisted contributions: Present", based on CONTRIBUTING.md. The match was the git log placeholder `%ai`, not a mention of AI. Fixed.
- pybids: "Assertions inside tests" listed `src/bids/tests/utils.py`, a helper module, as a test file without assertions. Fixed by excluding helper modules.
- pvlib-python: "Assertions inside tests" listed four test files as having no assertion. All four use `assert_allclose`, `assert_series_equal`, `assert_frame_equal`, or `assert_index_equal`, which the pattern missed. Fixed.
- pvlib-python: citation was reported missing, although the README has a "Recommended citation" section. Fixed.
- pvlib-python: the conda environment files under `ci/` were not recognized as a recorded environment. Fixed.

After these fixes, the remaining non-present findings on the two libraries were checked and are accurate as descriptions of the repository contents:

- pvlib-python declares dependencies with minimum versions and has no lock file. For a library this is often intentional, which is why the finding is "Needs attention" and asks a question rather than reporting a defect.
- pybids has no AGENTS.md or AI policy file, and no container or environment file.
