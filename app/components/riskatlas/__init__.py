"""Riskatlas: the full screen municipality map that opens the app.

One Streamlit component (``st.components.v2``, no iframe) draws all 290 outlines
as inline SVG. Every year is sent once, so moving the timeline recolours the map
in the browser. Python hears about three things only: the year when the timeline
is released, the municipality that is pinned, and the open button.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import COLORS, CONTRIBUTION_SCALES

HERE = Path(__file__).resolve().parent
CLASS_CODE = {"Låg": 0, "Medel": 1, "Hög": 2}
CONTRIB = [
    "contribution_debt",
    "contribution_unemployment",
    "contribution_dependency",
    "contribution_population",
    "contribution_tax_base",
]
COUNTIES = {
    "01": "Stockholms län", "03": "Uppsala län", "04": "Södermanlands län",
    "05": "Östergötlands län", "06": "Jönköpings län", "07": "Kronobergs län",
    "08": "Kalmar län", "09": "Gotlands län", "10": "Blekinge län", "12": "Skåne län",
    "13": "Hallands län", "14": "Västra Götalands län", "17": "Värmlands län",
    "18": "Örebro län", "19": "Västmanlands län", "20": "Dalarnas län",
    "21": "Gävleborgs län", "22": "Västernorrlands län", "23": "Jämtlands län",
    "24": "Västerbottens län", "25": "Norrbottens län",
}
TWIN_MAX_GAP = 0.02  # a twin has at most 2 % different debt per capita

# CSS variable in atlas.css -> token in src/config.py, the only place colours are set.
_CSS_TOKENS = {
    "slate": "slate",
    "ink": "primary",
    "text-2": "text_secondary",
    "text-3": "text_tertiary",
    "sheet": "card_bg",
    "on-slate": "on_slate",
    "on-slate-2": "on_slate_muted",
    "panel": "panel",
    "panel-border": "panel_border",
    "rule": "border",
    "low": "low_risk",
    "medium": "medium_risk",
    "high": "high_risk",
    "low-text": "low_risk_text",
    "high-text": "high_risk_text",
    "low-badge": "low_risk_badge",
    "medium-badge": "medium_risk_badge",
    "high-badge": "high_risk_badge",
}


def _css() -> str:
    tokens = "".join(f"--{name}:{COLORS[key]};" for name, key in _CSS_TOKENS.items())
    return f".atlas{{{tokens}}}" + (HERE / "atlas.css").read_text(encoding="utf-8")


_atlas = st.components.v2.component(
    "kri_riskatlas",
    html=(HERE / "atlas.html").read_text(encoding="utf-8"),
    css=_css(),
    js=(HERE / "atlas.js").read_text(encoding="utf-8"),
)


def find_twins(year_df: pd.DataFrame) -> dict[str, str]:
    """Same debt, opposite class.

    For each Hög or Låg municipality: the one in the opposite class whose debt per
    capita is closest the same year, if the gap is at most TWIN_MAX_GAP.
    """
    twins: dict[str, str] = {}
    high = year_df[year_df["risk_class"] == "Hög"]
    low = year_df[year_df["risk_class"] == "Låg"]
    for group, other in ((high, low), (low, high)):
        if other.empty:
            continue
        for row in group.itertuples():
            gap = (other["debt_per_capita"] - row.debt_per_capita).abs()
            best = gap.idxmin()
            if gap[best] <= TWIN_MAX_GAP * row.debt_per_capita:
                twins[row.municipality_code] = other.loc[best, "municipality_code"]
    return twins


@st.cache_data(show_spinner=False)
def atlas_payload(kri: pd.DataFrame, sensitivity: pd.DataFrame | None) -> dict:
    """Everything the browser needs, as compact lists, one entry per year."""
    df = kri.copy()
    df["municipality_code"] = df["municipality_code"].astype(str).str.zfill(4)
    if sensitivity is not None:
        s = sensitivity[["municipality_code", "year", "rank_p05", "rank_p95", "is_robust"]].copy()
        s["municipality_code"] = s["municipality_code"].astype(str).str.zfill(4)
        df = df.merge(s, on=["municipality_code", "year"], how="left")
    names = (
        df.drop_duplicates("municipality_code")
        .set_index("municipality_code")["municipality_name"]
        .to_dict()
    )
    years: dict[str, dict] = {}
    for year, sub in df.groupby("year"):
        twins = find_twins(sub.set_index("municipality_code", drop=False))
        rows = {}
        for r in sub.itertuples():
            low, high = getattr(r, "rank_p05", None), getattr(r, "rank_p95", None)
            has_band = low is not None and pd.notna(low) and pd.notna(high)
            rows[r.municipality_code] = [
                CLASS_CODE[r.risk_class],
                int(r.rank),
                round(float(r.kri_score), 6),
                [round(float(getattr(r, c)), 6) for c in CONTRIB],
                int(round(r.debt_per_capita)),
                round(float(r.unemployment), 1),
                round(float(r.population_growth), 1),
                round(float(r.tax_base_relative), 1),
                [int(low), int(high)] if has_band else None,
                twins.get(r.municipality_code),
                round(float(r.dependency_ratio), 3),
                bool(r.is_robust) if has_band else None,
            ]
        years[str(int(year))] = rows
    return {
        "names": names,
        "counties": COUNTIES,
        "years": years,
        "scales": list(CONTRIBUTION_SCALES),
    }


@st.cache_data(show_spinner=False)
def _outlines() -> dict:
    return json.loads((HERE / "kommunkarta.json").read_text(encoding="utf-8"))


def riskatlas(
    kri: pd.DataFrame,
    sensitivity: pd.DataFrame | None,
    *,
    year: int,
    pinned: str | None,
    on_year=lambda: None,
    on_pin=lambda: None,
    on_open=lambda: None,
    key: str = "riskatlas",
):
    """Mount the atlas. ``pinned`` is a municipality code or None."""
    return _atlas(
        data={**atlas_payload(kri, sensitivity), "map": _outlines(), "year": year, "pinned": pinned},
        key=key,
        on_ar_change=on_year,
        on_kommun_change=on_pin,
        on_oppna_change=on_open,
    )
