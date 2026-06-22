-- audit_queries.sql
-- Seven business questions translated into SQL.
-- Each query can be run individually by the Python script below.


-- QUESTION 1:
-- "Is our sector data clean? I want to make sure we're not
--  miscategorising accounts due to spelling errors."
-- What to look for: any value that looks like a typo
SELECT DISTINCT sector
FROM accounts
ORDER BY sector;


-- QUESTION 2:
-- "How many open deals have no account linked? We can't
--  forecast or assign territory if we don't know the company."
SELECT deal_stage, COUNT(*) AS missing_account_count
FROM sales_pipeline
WHERE account = '' OR account IS NULL
GROUP BY deal_stage;


-- QUESTION 3:
-- "What is our win rate broken down by industry sector?
--  I want to know where we should focus sales effort."
SELECT
    a.sector,
    COUNT(*) AS total_deals,
    SUM(CASE WHEN sp.deal_stage = 'Won' THEN 1 ELSE 0 END) AS won,
    ROUND(
        100.0 * SUM(CASE WHEN sp.deal_stage = 'Won' THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS win_rate_pct
FROM sales_pipeline sp
JOIN accounts a ON sp.account = a.account
GROUP BY a.sector
ORDER BY win_rate_pct DESC;


-- QUESTION 4:
-- "Who are our top performing agents by total revenue closed?
--  I want to identify who to put on our biggest accounts."
SELECT
    sales_agent,
    COUNT(*) AS deals_won,
    SUM(close_value) AS total_revenue
FROM sales_pipeline
WHERE deal_stage = 'Won'
GROUP BY sales_agent
ORDER BY total_revenue DESC
LIMIT 10;


-- QUESTION 5:
-- "Are there any Won deals with no close date recorded?
--  That would break our monthly revenue reporting."
SELECT COUNT(*) AS won_missing_close_date
FROM sales_pipeline
WHERE deal_stage = 'Won'
  AND (close_date = '' OR close_date IS NULL);


-- QUESTION 6:
-- "Which products are actually driving revenue vs just volume?
--  I want both the count of deals and the total value."
SELECT
    product,
    COUNT(*) AS deals_won,
    SUM(close_value) AS total_revenue,
    ROUND(AVG(close_value), 2) AS avg_deal_size
FROM sales_pipeline
WHERE deal_stage = 'Won'
GROUP BY product
ORDER BY total_revenue DESC;


-- QUESTION 7:
-- "Show me each manager's team performance — win rate and
--  total revenue — so I can run the regional review."
SELECT
    st.manager,
    st.regional_office,
    COUNT(*) AS total_deals,
    SUM(CASE WHEN sp.deal_stage = 'Won' THEN 1 ELSE 0 END) AS won,
    ROUND(
        100.0 * SUM(CASE WHEN sp.deal_stage = 'Won' THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS win_rate_pct,
    SUM(CASE WHEN sp.deal_stage = 'Won' THEN sp.close_value ELSE 0 END) AS total_revenue
FROM sales_pipeline sp
JOIN sales_teams st ON sp.sales_agent = st.sales_agent
GROUP BY st.manager
ORDER BY total_revenue DESC;