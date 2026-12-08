"""Prepara tabelas de importação e referências. A validação DAX ocorre no Power BI."""

import hashlib
import json
import os
import tempfile
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INTEGER_COLUMNS = [
    "Elegivel",
    "Atrasado",
    "DiasAtraso",
    "Nota",
    "AvaliacaoValida",
    "NotaBaixa",
    "FaixaID",
]


def metric_values(frame):
    eligible = frame.loc[frame.Elegivel.eq(1)]
    late = eligible.loc[eligible.Atrasado.eq(1)]
    reviewed = eligible.loc[eligible.AvaliacaoValida.eq(1)]
    ontime_reviews = reviewed.loc[reviewed.Atrasado.eq(0)]
    late_reviews = reviewed.loc[reviewed.Atrasado.eq(1)]
    return {
        "Pedidos": len(frame),
        "Elegiveis": len(eligible),
        "Atrasados": len(late),
        "TaxaAtraso": len(late) / len(eligible) if len(eligible) else None,
        "Avaliados": len(reviewed),
        "NotasBaixas": int(reviewed.NotaBaixa.sum()),
        "Cobertura": len(reviewed) / len(eligible) if len(eligible) else None,
        "TaxaNotasBaixas": float(reviewed.NotaBaixa.mean()) if len(reviewed) else None,
        "AvaliadosPontuais": len(ontime_reviews),
        "AvaliadosAtrasados": len(late_reviews),
        "TaxaNotasBaixasPontuais": float(ontime_reviews.NotaBaixa.mean())
        if len(ontime_reviews)
        else None,
        "TaxaNotasBaixasAtrasados": float(late_reviews.NotaBaixa.mean())
        if len(late_reviews)
        else None,
        "MedianaDiasAtraso": float(late.DiasAtraso.median()) if len(late) else None,
        "P90DiasAtraso": float(late.DiasAtraso.quantile(0.9)) if len(late) else None,
    }


def main():
    pointer = json.loads(
        (ROOT / "data/processed/current.json").read_text(encoding="utf-8")
    )
    sql = (ROOT / "sql/explore_deliveries.sql").read_text(encoding="utf-8")
    database = ROOT / "data/processed" / pointer["directory"] / "olist.duckdb"
    with duckdb.connect(str(database), read_only=True) as connection:
        connection.execute(sql)
        fact = connection.execute("""
            SELECT order_id AS PedidoID, purchase_date AS DataCompra,
                estimated_delivery_date AS DataPrevista, delivered_date AS DataEntrega,
                customer_state AS UF, order_status AS StatusPedido,
                delivery_eligible::INTEGER AS Elegivel,
                is_late::INTEGER AS Atrasado, delay_days AS DiasAtraso,
                review_score AS Nota,
                CASE WHEN review_score BETWEEN 1 AND 5 THEN 1 ELSE 0 END AS AvaliacaoValida,
                CASE WHEN review_score BETWEEN 1 AND 5 THEN is_low_review::INTEGER END AS NotaBaixa,
                CASE WHEN NOT delivery_eligible THEN 'Inelegivel'
                     WHEN is_late THEN 'Atrasado' ELSE 'Pontual' END AS Situacao,
                CASE WHEN NOT delivery_eligible THEN 5 WHEN delay_days = 0 THEN 0
                     WHEN delay_days <= 3 THEN 1 WHEN delay_days <= 7 THEN 2
                     WHEN delay_days <= 14 THEN 3 ELSE 4 END AS FaixaID
            FROM exploration_scope ORDER BY order_id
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
        bands_reference = connection.execute(
            "SELECT * FROM review_delay_bands ORDER BY band_order"
        ).df()
    for column in INTEGER_COLUMNS:
        fact[column] = fact[column].astype("Int64")
    calendar = pd.DataFrame({"Data": pd.date_range("2017-01-01", "2018-08-31")})
    calendar["Ano"] = calendar.Data.dt.year
    calendar["MesNumero"] = calendar.Data.dt.month
    calendar["AnoMesOrdem"] = calendar.Ano * 100 + calendar.MesNumero
    calendar["AnoMes"] = calendar.Data.dt.strftime("%Y-%m")
    months = [
        "jan",
        "fev",
        "mar",
        "abr",
        "mai",
        "jun",
        "jul",
        "ago",
        "set",
        "out",
        "nov",
        "dez",
    ]
    calendar["Mes"] = calendar.MesNumero.map(dict(enumerate(months, start=1)))
    dimensions = {
        "DimCalendario": calendar,
        "DimUF": pd.DataFrame({"UF": sorted(fact.UF.unique())}),
        "DimSituacao": pd.DataFrame(
            {"Situacao": ["Pontual", "Atrasado", "Inelegivel"], "Ordem": [0, 1, 2]}
        ),
        "DimFaixa": pd.DataFrame(
            {
                "FaixaID": range(6),
                "Faixa": [
                    "Pontual",
                    "1 a 3 dias",
                    "4 a 7 dias",
                    "8 a 14 dias",
                    "15+ dias",
                    "Inelegivel",
                ],
            }
        ),
    }
    if not fact.PedidoID.is_unique or fact.PedidoID.isna().any():
        raise ValueError("Granularidade inválida na tabela fato")
    for dimension, foreign, primary in [
        ("DimCalendario", "DataCompra", "Data"),
        ("DimUF", "UF", "UF"),
        ("DimSituacao", "Situacao", "Situacao"),
        ("DimFaixa", "FaixaID", "FaixaID"),
    ]:
        keys = dimensions[dimension][primary]
        if (
            keys.isna().any()
            or not keys.is_unique
            or not fact[foreign].isin(keys).all()
        ):
            raise ValueError(f"Relacionamento inválido com {dimension}")
    eligible = fact.loc[fact.Elegivel.eq(1)]
    assert fact.loc[fact.Elegivel.eq(0), ["Atrasado", "DiasAtraso"]].isna().all().all()
    assert eligible.Atrasado.notna().all() and eligible.DiasAtraso.notna().all()
    assert eligible.Atrasado.eq(1).equals(eligible.DiasAtraso.gt(0))
    assert fact.loc[fact.AvaliacaoValida.eq(0), "NotaBaixa"].isna().all()
    expected = metric_values(fact)
    assert expected["Pedidos"] == int(monthly.total_orders.sum())
    assert expected["Elegiveis"] == int(monthly.eligible_orders.sum())
    assert expected["Atrasados"] == int(monthly.late_orders.sum())
    assert expected["Avaliados"] == int(reviews.reviewed_orders.sum())
    assert expected["NotasBaixas"] == int(reviews.low_review_orders.sum())
    # Conferência independente de cada UF e cada mês, usando a tabela exportada.
    controls = [{"Filtro": "Total", "Chave": "Recorte", **expected}]
    for row in states.itertuples(index=False):
        measured = metric_values(fact.loc[fact.UF.eq(row.customer_state)])
        assert measured["Elegiveis"] == row.eligible_orders
        assert measured["Atrasados"] == row.late_orders
        assert abs(measured["TaxaAtraso"] - row.late_rate) < 1e-12
        controls.append({"Filtro": "UF", "Chave": row.customer_state, **measured})
    purchase_month = fact.DataCompra.dt.to_period("M")
    for row in monthly.itertuples(index=False):
        label = row.purchase_month.strftime("%Y-%m")
        measured = metric_values(fact.loc[purchase_month.eq(label)])
        assert measured["Pedidos"] == row.total_orders
        assert measured["Elegiveis"] == row.eligible_orders
        assert measured["Atrasados"] == row.late_orders
        controls.append({"Filtro": "Mes", "Chave": label, **measured})
    for state in ["SP", "RJ"]:
        selected = fact.loc[fact.UF.eq(state) & purchase_month.eq("2018-03")]
        controls.append(
            {"Filtro": "MesUF", "Chave": f"2018-03/{state}", **metric_values(selected)}
        )
    for row in bands_reference.itertuples(index=False):
        measured = metric_values(fact.loc[fact.FaixaID.eq(row.band_order)])
        assert measured["Avaliados"] == row.reviewed_orders
        assert measured["NotasBaixas"] == row.low_review_orders
    empty = metric_values(fact.iloc[0:0])
    assert empty["Pedidos"] == 0 and empty["TaxaAtraso"] is None
    controls.append({"Filtro": "Vazio", "Chave": "Sem pedidos", **empty})
    relationships = [
        {"from": "DimCalendario.Data", "to": "FatoPedidos.DataCompra"},
        {"from": "DimUF.UF", "to": "FatoPedidos.UF"},
        {"from": "DimSituacao.Situacao", "to": "FatoPedidos.Situacao"},
        {"from": "DimFaixa.FaixaID", "to": "FatoPedidos.FaixaID"},
    ]
    digest = hashlib.sha256(
        pointer["version"].encode() + sql.encode() + Path(__file__).read_bytes()
    ).hexdigest()
    output = ROOT / "data/processed/powerbi"
    versions = output / "versions"
    versions.mkdir(parents=True, exist_ok=True)
    version = versions / digest
    with tempfile.TemporaryDirectory(dir=versions) as temporary:
        staging = Path(temporary) / "validated"
        staging.mkdir()
        for name, table in {"FatoPedidos": fact, **dimensions}.items():
            table.to_csv(staging / f"{name}.csv", index=False, date_format="%Y-%m-%d")
        restored = pd.read_csv(
            staging / "FatoPedidos.csv",
            dtype={name: "Int64" for name in INTEGER_COLUMNS},
            parse_dates=["DataCompra", "DataPrevista", "DataEntrega"],
        )
        assert metric_values(restored) == expected
        assert restored.PedidoID.equals(fact.PedidoID)
        pd.DataFrame(controls).to_csv(staging / "validation_reference.csv", index=False)
        manifest = {
            "source_version": pointer["version"],
            "export_version": digest,
            "tables": {
                name: len(table)
                for name, table in {"FatoPedidos": fact, **dimensions}.items()
            },
            "scope": {"start_inclusive": "2017-01-01", "end_exclusive": "2018-09-01"},
            "relationships": relationships,
            "cardinality": "one-to-many",
            "filter_direction": "dimension-to-fact",
            "expected_measures": expected,
            "dax_engine_validation": "pending_power_bi_access",
        }
        (staging / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        if not version.exists():
            staging.rename(version)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=output, delete=False, encoding="utf-8"
    ) as temporary:
        json.dump(
            {"version": digest, "directory": f"versions/{digest}"}, temporary, indent=2
        )
        pointer_path = temporary.name
    os.replace(pointer_path, output / "current.json")
    print(json.dumps(manifest["tables"], ensure_ascii=False))
    print(json.dumps(expected, ensure_ascii=False))
    print(f"Fontes preparadas em {version}")


if __name__ == "__main__":
    main()
