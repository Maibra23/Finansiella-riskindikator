"""Tests for the design tokens in src/config.py and their mirror in .streamlit/config.toml.

The palette carries meaning (risk class, sign of a contribution, indicator), so a
changed value must stay readable and distinguishable, also with colour vision
deficiency. The theme file repeats some values by necessity; it must not drift.
"""

import itertools
import re
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.config import COLORS, CONTRIBUTION_SCALES, INDICATOR_COLORS, RISK_CLASS_COLORS

ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = ROOT / "data" / "processed" / "kri_results.parquet"

# Machado et al. (2009), severity 1.0, applied to linear RGB.
VISION = {
    "normal": np.eye(3),
    "deuteranopia": np.array(
        [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]
    ),
    "protanopia": np.array(
        [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]
    ),
    "tritanopia": np.array(
        [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]
    ),
}


def _linear(hex_color: str) -> np.ndarray:
    v = np.array([int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def _contrast(a: str, b: str) -> float:
    """WCAG contrast ratio."""
    lum = sorted((float(_linear(c) @ [0.2126, 0.7152, 0.0722]) for c in (a, b)), reverse=True)
    return (lum[0] + 0.05) / (lum[1] + 0.05)


def _lab(hex_color: str, vision: np.ndarray) -> np.ndarray:
    rgb = np.clip(vision @ _linear(hex_color), 0, 1)
    to_xyz = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = to_xyz @ rgb / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def _closest_pair(colors: dict[str, str], vision: str) -> float:
    """Smallest CIE76 colour difference between any two colours."""
    labs = [_lab(c, VISION[vision]) for c in colors.values()]
    return min(float(np.linalg.norm(a - b)) for a, b in itertools.combinations(labs, 2))


def _theme() -> dict:
    return tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))["theme"]


@pytest.mark.parametrize(
    "token",
    [
        "text_primary", "text_secondary", "text_tertiary", "accent_text",
        "low_risk_text", "medium_risk_text", "high_risk_text",
    ],
)
@pytest.mark.parametrize("surface", ["bg", "surface_muted"])
def test_text_is_readable_on_light_surfaces(token, surface):
    assert _contrast(COLORS[token], COLORS[surface]) >= 4.5


@pytest.mark.parametrize("token", ["low_risk_badge", "medium_risk_badge", "high_risk_badge", "primary"])
def test_white_text_is_readable_on_solid_fills(token):
    assert _contrast("#FFFFFF", COLORS[token]) >= 4.5


@pytest.mark.parametrize("text", ["on_slate", "on_slate_muted"])
@pytest.mark.parametrize("surface", ["slate", "sidebar", "panel"])
def test_text_is_readable_on_dark_surfaces(text, surface):
    assert _contrast(COLORS[text], COLORS[surface]) >= 4.5


@pytest.mark.parametrize("risk_class", list(RISK_CLASS_COLORS))
def test_class_fills_stand_out_on_the_slate_map(risk_class):
    assert _contrast(RISK_CLASS_COLORS[risk_class], COLORS["slate"]) >= 3.0


@pytest.mark.parametrize("indicator", list(INDICATOR_COLORS))
def test_indicator_colours_stand_out_on_white(indicator):
    assert _contrast(INDICATOR_COLORS[indicator], COLORS["bg"]) >= 3.0


@pytest.mark.parametrize("vision", list(VISION))
def test_colours_stay_apart_with_colour_vision_deficiency(vision):
    assert _closest_pair(RISK_CLASS_COLORS, vision) >= 25
    assert _closest_pair(INDICATOR_COLORS, vision) >= 19


@pytest.mark.parametrize("vision", list(VISION))
def test_indicators_do_not_look_like_risk_classes(vision):
    for risk, indicator in itertools.product(RISK_CLASS_COLORS.values(), INDICATOR_COLORS.values()):
        diff = np.linalg.norm(_lab(risk, VISION[vision]) - _lab(indicator, VISION[vision]))
        assert diff >= 19, (risk, indicator)


def test_theme_file_mirrors_the_tokens():
    theme = _theme()
    expected = {
        "primaryColor": "primary",
        "backgroundColor": "bg",
        "secondaryBackgroundColor": "surface_muted",
        "textColor": "text_primary",
        "borderColor": "border",
        "linkColor": "low_risk_text",
        "dataframeHeaderBackgroundColor": "surface_muted",
        "greenColor": "low_risk_text",
        "greenTextColor": "low_risk_text",
        "redColor": "high_risk_text",
        "redTextColor": "high_risk_text",
        "orangeColor": "medium_risk_text",
        "orangeTextColor": "medium_risk_text",
        "blueColor": "text_secondary",
    }
    assert {k: theme[k] for k in expected} == {k: COLORS[v] for k, v in expected.items()}
    assert theme["chartCategoricalColors"] == list(INDICATOR_COLORS.values())

    sidebar = {
        "backgroundColor": "sidebar",
        "secondaryBackgroundColor": "panel",
        "textColor": "on_slate",
        "borderColor": "panel_border",
    }
    assert {k: theme["sidebar"][k] for k in sidebar} == {k: COLORS[v] for k, v in sidebar.items()}


def test_theme_fonts_are_shipped_with_the_app():
    for face in _theme()["fontFaces"]:
        assert (ROOT / face["url"]).is_file(), face["url"]


def test_pages_and_the_pdf_use_tokens_instead_of_hex_colours():
    files = [
        *(ROOT / "app" / "views").glob("*.py"),
        *(ROOT / "app" / "ui").glob("*.py"),
        ROOT / "src" / "report_gen.py",
    ]
    offenders = [
        f"{path.relative_to(ROOT)}: {match}"
        for path in files
        for match in re.findall(r"#[0-9A-Fa-f]{6}\b", path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def test_contribution_axis_covers_every_municipality():
    if not RESULTS_PATH.exists():
        pytest.skip("kri_results.parquet not built")
    df = pd.read_parquet(RESULTS_PATH)
    largest = df.filter(like="contribution_").abs().max().max()
    assert largest <= CONTRIBUTION_SCALES[-1]
