# Contributing

Issues and pull requests are welcome once the repository is published.

- Keep checks deterministic and evidence-based. A finding must point to the files it is based on.
- Add a unit test for every new check or changed heuristic.
- If a check uses an AI model in the future, its output must be labeled as model-generated and kept separate from the deterministic findings.
- Run `python -m pytest -q` before opening a pull request.
