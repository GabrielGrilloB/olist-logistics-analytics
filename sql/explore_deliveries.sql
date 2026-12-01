-- Views temporárias. O banco auditado permanece aberto somente para leitura.
-- Recorte de compras, incluindo janeiro/2017 e agosto/2018 completos no calendário.
CREATE OR REPLACE TEMP VIEW exploration_scope AS
SELECT * FROM analytics_orders
WHERE purchase_date >= DATE '2017-01-01'
  AND purchase_date < DATE '2018-09-01';

CREATE OR REPLACE TEMP VIEW monthly_deliveries AS
SELECT DATE_TRUNC('month', purchase_date)::DATE AS purchase_month,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE delivery_eligible) AS eligible_orders,
    COUNT(*) FILTER (WHERE is_late) AS late_orders,
    COUNT(*) FILTER (WHERE is_late)::DOUBLE
        / NULLIF(COUNT(*) FILTER (WHERE delivery_eligible), 0) AS late_rate
FROM exploration_scope
GROUP BY 1;

CREATE OR REPLACE TEMP VIEW state_deliveries AS
SELECT customer_state,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE delivery_eligible) AS eligible_orders,
    COUNT(*) FILTER (WHERE is_late) AS late_orders,
    COUNT(*) FILTER (WHERE is_late)::DOUBLE
        / NULLIF(COUNT(*) FILTER (WHERE delivery_eligible), 0) AS late_rate,
    MEDIAN(delay_days) FILTER (WHERE is_late) AS median_delay_days,
    QUANTILE_CONT(delay_days, 0.9) FILTER (WHERE is_late) AS p90_delay_days,
    COUNT(*) FILTER (WHERE is_late AND review_score BETWEEN 1 AND 5) AS reviewed_late_orders,
    COUNT(*) FILTER (WHERE is_late AND is_low_review) AS low_review_late_orders,
    COUNT(*) FILTER (WHERE is_late AND is_low_review)::DOUBLE
        / NULLIF(COUNT(*) FILTER (WHERE is_late AND review_score BETWEEN 1 AND 5), 0)
        AS late_low_review_rate
FROM exploration_scope
GROUP BY 1;

CREATE OR REPLACE TEMP VIEW review_groups AS
SELECT is_late,
    COUNT(*) AS eligible_orders,
    COUNT(*) FILTER (WHERE review_score BETWEEN 1 AND 5) AS reviewed_orders,
    COUNT(*) FILTER (WHERE is_low_review) AS low_review_orders,
    COUNT(*) FILTER (WHERE review_score BETWEEN 1 AND 5)::DOUBLE / COUNT(*) AS review_coverage,
    COUNT(*) FILTER (WHERE is_low_review)::DOUBLE
        / NULLIF(COUNT(*) FILTER (WHERE review_score BETWEEN 1 AND 5), 0) AS low_review_rate
FROM exploration_scope
WHERE delivery_eligible
GROUP BY 1;

CREATE OR REPLACE TEMP VIEW review_delay_bands AS
WITH classified AS (
    SELECT *, CASE
        WHEN delay_days = 0 THEN 0
        WHEN delay_days <= 3 THEN 1
        WHEN delay_days <= 7 THEN 2
        WHEN delay_days <= 14 THEN 3
        ELSE 4 END AS band_order
    FROM exploration_scope
    WHERE delivery_eligible
)
SELECT band_order,
    CASE band_order WHEN 0 THEN 'Pontual'
        WHEN 1 THEN '1–3 dias' WHEN 2 THEN '4–7 dias'
        WHEN 3 THEN '8–14 dias' ELSE '15+ dias' END AS delay_band,
    COUNT(*) AS eligible_orders,
    COUNT(*) FILTER (WHERE review_score BETWEEN 1 AND 5) AS reviewed_orders,
    COUNT(*) FILTER (WHERE is_low_review) AS low_review_orders,
    COUNT(*) FILTER (WHERE review_score BETWEEN 1 AND 5)::DOUBLE / COUNT(*) AS review_coverage,
    COUNT(*) FILTER (WHERE is_low_review)::DOUBLE
        / NULLIF(COUNT(*) FILTER (WHERE review_score BETWEEN 1 AND 5), 0) AS low_review_rate
FROM classified
GROUP BY 1;

-- Comparação descritiva adicional dentro da mesma combinação mês/UF.
-- Limite de 30 avaliações por grupo é uma escolha de escopo, sem teste de significância.
CREATE OR REPLACE TEMP VIEW comparable_month_states AS
SELECT DATE_TRUNC('month', purchase_date)::DATE AS purchase_month, customer_state,
    COUNT(*) FILTER (WHERE NOT is_late) AS ontime_reviewed,
    COUNT(*) FILTER (WHERE is_late) AS late_reviewed,
    COUNT(*) FILTER (WHERE NOT is_late AND is_low_review) AS ontime_low,
    COUNT(*) FILTER (WHERE is_late AND is_low_review) AS late_low
FROM exploration_scope
WHERE delivery_eligible AND review_score BETWEEN 1 AND 5
GROUP BY 1, 2
HAVING COUNT(*) FILTER (WHERE NOT is_late) >= 30
   AND COUNT(*) FILTER (WHERE is_late) >= 30;

CREATE OR REPLACE TEMP VIEW standardized_review_comparison AS
SELECT COUNT(*) AS comparable_strata,
    SUM(ontime_reviewed + late_reviewed) AS reviewed_orders_in_strata,
    SUM(ontime_low)::DOUBLE / NULLIF(SUM(ontime_reviewed), 0) AS crude_ontime_rate,
    SUM(late_low)::DOUBLE / NULLIF(SUM(late_reviewed), 0) AS crude_late_rate,
    SUM((ontime_low::DOUBLE / ontime_reviewed) * (ontime_reviewed + late_reviewed))
        / NULLIF(SUM(ontime_reviewed + late_reviewed), 0) AS standardized_ontime_rate,
    SUM((late_low::DOUBLE / late_reviewed) * (ontime_reviewed + late_reviewed))
        / NULLIF(SUM(ontime_reviewed + late_reviewed), 0) AS standardized_late_rate
FROM comparable_month_states;
