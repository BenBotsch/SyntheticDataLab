# Contributing

`develop` is the working branch and `main` contains releases. Commits follow [Conventional Commits](https://www.conventionalcommits.org/).

1. Choose a feature with the status `ready` in the [backlog](docs/planning/backlog.md).
2. Set its status to `in_progress` in the feature file and in the backlog in the same commit.
3. Work according to [AGENTS.md](AGENTS.md) and the [definition of done](docs/planning/definition-of-done.md).
4. Run the checks.

```sh
python scripts/validate_planning.py
python -m unittest discover -s tests
```

The checks need Python 3.12 and no further packages. Tests that need the models or ResearchKit are skipped then. CI runs them on Ubuntu. A second job builds the wheel with [uv](https://docs.astral.sh/uv/), installs it with the models and the released packages of ResearchKit and runs the tests on Ubuntu and Windows.
