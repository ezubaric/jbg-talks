"""Recreate the two DiscoTrace cross-perplexity heatmaps on one color scale.

Run: python rebuild_perplexity.py
Requires: pandas, plotnine (and plotnine's plotting dependencies).
"""

from pathlib import Path

import pandas as pd
from plotnine import (
    aes,
    coord_equal,
    element_text,
    geom_text,
    geom_tile,
    ggplot,
    labs,
    scale_color_identity,
    scale_fill_gradientn,
    scale_x_discrete,
    scale_y_discrete,
    theme,
    theme_bw,
)


HERE = Path(__file__).resolve().parent
COMMUNITIES = [
    "AskEconomics", "AskHistorians", "asklinguistics", "history",
    "ScienceBasedParenting", "beyondthebump", "explainlikeimfive",
    "NoStupidQuestions", "OutOfTheLoop",
]
PALETTE = [
    "#ffffe5", "#fff7bc", "#fee391", "#fec44f",
    "#fe9929", "#ec7014", "#cc4c02", "#7f0000",
]
COLOR_LIMITS = (5, 66)
COLOR_BREAKS = (5, 7, 10, 15, 25, 40, 65)


def load_values() -> pd.DataFrame:
    wide = pd.read_csv(HERE / "perplexity_values.csv")
    assert len(wide) == 18 and set(wide["model"]) == {"human", "haiku-4.5"}
    assert all(len(wide[wide["model"] == model]) == 9 for model in ("human", "haiku-4.5"))
    long = wide.melt(
        id_vars=["model", "trained_on"], value_vars=COMMUNITIES,
        var_name="evaluated_on", value_name="perplexity",
    )
    long["label"] = long["perplexity"].map(lambda value: f"{value:.1f}")
    long["label_color"] = long["perplexity"].map(
        lambda value: "#ffffff" if value >= 35 else "#242424"
    )
    return long


def heatmap(values: pd.DataFrame, model: str):
    subset = values[values["model"] == model]
    return (
        ggplot(subset, aes(x="evaluated_on", y="trained_on", fill="perplexity"))
        + geom_tile(color="white", size=0.5)
        + geom_text(aes(label="label", color="label_color"), size=10)
        + scale_color_identity(guide=None)
        + scale_fill_gradientn(
            colors=PALETTE, trans="log10",
            limits=COLOR_LIMITS, breaks=COLOR_BREAKS,
            name="Cross-perplexity\n(log color scale)",
        )
        + scale_x_discrete(limits=COMMUNITIES)
        + scale_y_discrete(limits=list(reversed(COMMUNITIES)))
        + coord_equal()
        + labs(
            title="Human answering strategies" if model == "human" else "Haiku 4.5 answering strategies",
            x="Evaluated on", y="Trained on",
        )
        + theme_bw()
        + theme(
            figure_size=(11, 7.6),
            axis_text_x=element_text(rotation=42, ha="right", size=10),
            axis_text_y=element_text(size=10),
            axis_title=element_text(size=12),
            plot_title=element_text(size=16, weight="bold"),
            legend_title=element_text(size=11),
            legend_text=element_text(size=10),
        )
    )


def main() -> None:
    values = load_values()
    for model, filename in (
        ("human", "cross_reddit_perplexity_human_consistent.png"),
        ("haiku-4.5", "cross_reddit_perplexity_haiku_consistent.png"),
    ):
        heatmap(values, model).save(HERE / filename, dpi=180, verbose=False)


if __name__ == "__main__":
    main()
