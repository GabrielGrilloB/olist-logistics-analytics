"""Verifica filtros e denominadores em uma pequena população conhecida."""

from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
import pytest


def test_exploration_scope_and_review_denominators():
    rows = []
    for late in [False, True]:
        for index in range(30):
            low = index < (15 if late else 1)
            rows.append(
                {
                    "purchase_date": date(2018, 1, 5),
                    "customer_state": "SP",
                    "delivery_eligible": True,
                    "is_late": late,
                    "delay_days": 2 if late else 0,
                    "review_score": 1 if low else 5,
                    "is_low_review": low,
                }
            )
    rows += [
        {**rows[-1], "review_score": None, "is_low_review": None},
        {**rows[-1], "delivery_eligible": False, "is_late": None, "delay_days": None},
        {**rows[-1], "purchase_date": date(2016, 12, 31)},
    ]
    with duckdb.connect() as connection:
        connection.register("analytics_orders", pd.DataFrame(rows))
        sql = Path(__file__).resolve().parents[1] / "sql/explore_deliveries.sql"
        connection.execute(sql.read_text(encoding="utf-8"))
        assert (
            connection.execute("SELECT COUNT(*) FROM exploration_scope").fetchone()[0]
            == 62
        )
        monthly = connection.execute("SELECT * FROM monthly_deliveries").df().iloc[0]
        assert monthly.eligible_orders == 61
        assert monthly.late_orders == 31
        assert monthly.late_rate == pytest.approx(31 / 61)
        late = (
            connection.execute("SELECT * FROM review_groups WHERE is_late").df().iloc[0]
        )
        assert late.reviewed_orders == 30
        assert late.low_review_orders == 15
        assert late.low_review_rate == pytest.approx(0.5)
        assert late.review_coverage == pytest.approx(30 / 31)
        standardized = (
            connection.execute("SELECT * FROM standardized_review_comparison")
            .df()
            .iloc[0]
        )
        assert standardized.comparable_strata == 1
        assert standardized.standardized_ontime_rate == pytest.approx(1 / 30)
        assert standardized.standardized_late_rate == pytest.approx(0.5)
