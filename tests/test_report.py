"""Layout of the PDF report: one page per chapter and no empty page at the end."""

from __future__ import annotations

import re

import pytest

from app.data import load_kri_data
from src.report_gen import generate_report


@pytest.mark.parametrize("year", [2010, 2024])
def test_cover_plus_one_page_per_chapter(year: int) -> None:
    pdf = generate_report(kri_df=load_kri_data(), report_year=year)
    assert len(re.findall(rb"/Type /Page\b", pdf)) == 5
