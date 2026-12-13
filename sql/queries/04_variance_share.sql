-- Question: how much of the spread in KRI between municipalities does each factor explain?
-- SQL: aggregate statistics covar_samp and var_samp, grouped over the long view.
-- Because KRI is the sum of the contributions, cov(contribution, KRI) / var(KRI)
-- splits the variance into shares that add up to 1.
-- README (2024): unemployment 24 %, tax base 22 %, dependency 18 %, population 18 %, debt 17 %.
WITH latest AS (
    SELECT c.factor, c.contribution, r.kri_score
    FROM contribution_long c
    JOIN results r USING (municipality_code, year)
    WHERE c.year = (SELECT max(year) FROM results)
)
SELECT factor,
       covar_samp(contribution, kri_score) / var_samp(kri_score) AS variance_share
FROM latest
GROUP BY factor
ORDER BY variance_share DESC;
