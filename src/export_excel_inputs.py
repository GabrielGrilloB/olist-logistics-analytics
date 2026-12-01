"""Exporta contagens agregadas e referências SQL para a reconciliação no Excel."""

import hashlib
import json
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    pointer = json.loads(
        (ROOT / "data/processed/current.json").read_text(encoding="utf-8")
    )
    database = ROOT / "data/processed" / pointer["directory"] / "olist.duckdb"
    sql = (ROOT / "sql/explore_deliveries.sql").read_text(encoding="utf-8")
    with duckdb.connect(str(database), read_only=True) as connection:
        connection.execute(sql)
        base = connection.execute("""
            SELECT DATE_TRUNC('month', purchase_date)::DATE AS purchase_month,
                customer_state,
                CASE WHEN NOT delivery_eligible THEN 'Inelegivel'
                     WHEN is_late THEN 'Atrasado' ELSE 'Pontual' END AS delivery_group,
                COUNT(*) AS orders,
                COUNT(*) FILTER (WHERE delivery_eligible AND review_score BETWEEN 1 AND 5) AS reviewed,
                COUNT(*) FILTER (WHERE delivery_eligible AND is_low_review) AS low_reviews
            FROM exploration_scope
            GROUP BY 1, 2, 3 ORDER BY 1, 2, 3
        """).df()
        monthly = connection.execute(
            "SELECT * FROM monthly_deliveries ORDER BY purchase_month"
        ).df()
        states = connection.execute(
            "SELECT * FROM state_deliveries ORDER BY customer_state"
        ).df()
        reviews = connection.execute(
            "SELECT * FROM review_groups ORDER BY is_late"
        ).df()
    # Verificação independente das contagens usadas como entrada, sem taxas prontas.
    assert base.orders.sum() == monthly.total_orders.sum() == states.total_orders.sum()
    assert (
        base.loc[base.delivery_group != "Inelegivel", "orders"].sum()
        == monthly.eligible_orders.sum()
    )
    assert (
        base.loc[base.delivery_group == "Atrasado", "orders"].sum()
        == monthly.late_orders.sum()
    )
    assert base.reviewed.sum() == reviews.reviewed_orders.sum()
    assert base.low_reviews.sum() == reviews.low_review_orders.sum()
    output = ROOT / "data/processed/excel_inputs"
    output.mkdir(parents=True, exist_ok=True)
    base.to_csv(output / "base.csv", index=False)
    references = []
    for row in monthly.itertuples(index=False):
        references.append(
            [
                "Mes",
                row.purchase_month.strftime("%Y-%m-%d"),
                row.total_orders,
                row.eligible_orders,
                row.late_orders,
                row.late_rate,
                None,
                None,
                None,
                None,
            ]
        )
    for row in states.itertuples(index=False):
        references.append(
            [
                "UF",
                row.customer_state,
                row.total_orders,
                row.eligible_orders,
                row.late_orders,
                row.late_rate,
                None,
                None,
                None,
                None,
            ]
        )
    for row in reviews.itertuples(index=False):
        references.append(
            [
                "Avaliacao",
                "Atrasado" if row.is_late else "Pontual",
                None,
                row.eligible_orders,
                None,
                None,
                row.reviewed_orders,
                row.low_review_orders,
                row.review_coverage,
                row.low_review_rate,
            ]
        )
    columns = [
        "type",
        "key",
        "total",
        "eligible",
        "late",
        "late_rate",
        "reviewed",
        "low",
        "coverage",
        "low_rate",
    ]
    pd.DataFrame(references, columns=columns).to_csv(
        output / "sql_reference.csv", index=False
    )
    typed_base = [
        [
            row.purchase_month.strftime("%Y-%m-%d"),
            row.customer_state,
            row.delivery_group,
            int(row.orders),
            int(row.reviewed),
            int(row.low_reviews),
        ]
        for row in base.itertuples(index=False)
    ]
    payload = {
        "source_version": pointer["version"],
        "sql_sha256": hashlib.sha256(sql.encode()).hexdigest(),
        "base": typed_base,
        "reference": references,
        "counts": {
            "orders": int(base.orders.sum()),
            "eligible": int(monthly.eligible_orders.sum()),
            "late": int(monthly.late_orders.sum()),
        },
    }
    (output / "inputs.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"Exportadas {len(base)} linhas agregadas e {len(references)} referencias SQL."
    )
    print(json.dumps(payload["counts"]))


if __name__ == "__main__":
    main()
