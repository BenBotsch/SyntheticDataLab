r"""Draw the learning curve of the two real baselines from the raw scores of the report.

The values come from `reports/trtr-baseline/scores.jsonl`, so no number is typed by hand. Run it
from the repository root:

    uv run --no-project --with "figurekit @ git+https://github.com/BenBotsch/FigureKit@d3040f8" \
        python docs/readme/figures.py
"""

import json
from functools import partial
from pathlib import Path
from statistics import fmean

import figkit
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

OUT = Path(__file__).resolve().parent
SCORES = OUT.parents[1] / "reports" / "trtr-baseline" / "scores.jsonl"
MODELS = {"ridge": "Ridge", "catboost": "CatBoost"}

Errors = dict[str, dict[int, list[float]]]


def load() -> Errors:
    """Return the test errors of each model for every number of training days."""
    errors: Errors = {model: {} for model in MODELS}
    for line in SCORES.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        model, days = row["run_id"].split(".")[1].split("-d")
        errors[model].setdefault(int(days), []).append(row["estimate"])
    return errors


def draw(errors: Errors, theme: figkit.Theme) -> Figure:
    """Return one line per model through the mean of the seeds and one dot per seed."""
    figure, axis = plt.subplots(figsize=(6.4, 3.6))
    for color, (model, name) in zip(theme.series, MODELS.items(), strict=False):
        days = sorted(errors[model])
        means = [fmean(errors[model][amount]) for amount in days]
        axis.plot(days, means, color=color, lw=2, label=name)
        axis.scatter(
            [amount for amount in days for _ in errors[model][amount]],
            [value for amount in days for value in errors[model][amount]],
            color=color,
            s=40,
            zorder=3,
        )

    amounts = sorted(errors["ridge"])
    axis.set_xscale("log")
    axis.set_xticks(amounts, [str(amount) for amount in amounts])
    axis.minorticks_off()
    axis.set_ylim(0, 110)
    axis.set_xlabel("Real training days, logarithmic scale")
    axis.set_ylabel("Mean absolute error in rentals")
    figkit.grid(axis, "y")
    figkit.title(axis, "Error on the sealed real test", theme)
    figkit.legend_top(axis)
    return figure


def main() -> None:
    """Write the figure in a light and a dark version."""
    figkit.render(OUT, "results", partial(draw, load()), outputs=(figkit.SVG,))


if __name__ == "__main__":
    main()
