"""The SQL layer must give the same answers as the pandas pipeline.

Each test runs one query from sql/queries against an in-memory DuckDB database
built from data/processed, and compares it with an independent pandas
computation or with a figure quoted in the README.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

duckdb = pytest.importorskip("duckdb")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sql"))
from build_database import connect, run_query  # noqa: E402

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def con():
    c = connect(":memory:")
    yield c
    c.close()


@pytest.fixture(scope="module")
def results() -> pd.DataFrame:
    return pd.read_parquet(ROOT / "data" / "processed" / "kri_results.parquet")


def test_every_query_runs(con):
    for path in sorted((ROOT / "sql" / "queries").glob("*.sql")):
        assert run_query(con, path.stem) is not None, path.name


def test_rank_window_function_matches_published_rank(con):
    df = run_query(con, "01_ranking_per_year")
    assert len(df) == 4350
    assert (df["rank_sql"] == df["rank_published"]).all()


def test_ten_most_indebted_span_ranks_6_to_245(con):
    df = run_query(con, "02_debt_is_not_risk")
    assert len(df) == 10
    assert df["risk_rank"].min() == 6
    assert df["risk_rank"].max() == 245


def test_decomposition_sums_to_kri(con, results):
    df = run_query(con, "03_risk_decomposition")
    latest = results[results["year"] == results["year"].max()].set_index("municipality_name")
    for name, grp in df.groupby("municipality_name"):
        assert grp["contribution"].sum() == pytest.approx(latest.loc[name, "kri_score"], abs=0.03)


def test_variance_share_matches_pandas(con, results):
    df = run_query(con, "04_variance_share").set_index("factor")["variance_share"]
    latest = results[results["year"] == results["year"].max()]
    cols = [f"contribution_{k}" for k in ("debt", "unemployment", "dependency", "population", "tax_base")]
    cov = latest[cols].cov()
    expected = {c.removeprefix("contribution_"): cov[c].sum() / latest["kri_score"].var() for c in cols}
    for factor, share in expected.items():
        assert df[factor] == pytest.approx(share, abs=1e-9)
    assert df.sum() == pytest.approx(1.0, abs=1e-9)


def test_rank_persistence_matches_spearman(con, results):
    df = run_query(con, "05_rank_persistence")
    ranks = results.pivot(index="municipality_code", columns="year", values="rank")
    years = sorted(ranks.columns)
    expected = np.mean([ranks[a].corr(ranks[b], method="spearman") for a, b in zip(years, years[1:])])
    assert df["mean_consecutive"].iloc[0] == pytest.approx(expected, abs=1e-9)
    assert round(expected, 2) == 0.97


def test_28_municipalities_always_high_risk(con):
    assert len(run_query(con, "06_always_high_risk")) == 28


def test_biggest_movers_include_readme_examples(con):
    df = run_query(con, "07_biggest_movers").set_index("municipality_name")
    assert (df.loc["Malmö", "rank_first"], df.loc["Malmö", "rank_last"]) == (243, 51)
    assert (df.loc["Jokkmokk", "rank_first"], df.loc["Jokkmokk", "rank_last"]) == (78, 248)


def test_robustness_summary_2024(con):
    df = run_query(con, "08_robustness_summary").set_index("year")
    row = df.loc[2024]
    assert (row["robust"], row["boundary_cases"], row["published_equals_modal"]) == (235, 55, 288)


def test_kiruna_interval(con):
    df = run_query(con, "09_most_uncertain_ranks").set_index("municipality_name")
    assert tuple(df.loc["Kiruna", ["rank", "rank_p05", "rank_p95"]]) == (205, 160, 242)


def test_panel_is_complete(con):
    row = run_query(con, "10_data_quality").iloc[0]
    assert (row["rows"], row["municipalities"], row["years"]) == (4350, 290, 15)
    assert row["duplicate_rows"] == 0
    assert row["rows_with_missing_values"] == 0
