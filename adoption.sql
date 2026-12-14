WITH campaign_by_workspace AS (
    SELECT workspace_id, COUNT(*) AS clicks
    FROM campaign
    WHERE day >= :start AND day < :end AND action = 'click'
    GROUP BY workspace_id
),
product_by_workspace AS (
    SELECT workspace_id,
           SUM(CASE WHEN outcome = 'generated' THEN 1 ELSE 0 END) AS successes,
           SUM(CASE WHEN outcome = 'failed' THEN 1 ELSE 0 END) AS failures
    FROM activity
    WHERE day >= :start AND day < :end AND feature = :feature
    GROUP BY workspace_id
),
signals AS (
    SELECT r.workspace_id, COALESCE(c.clicks, 0) AS clicks,
           COALESCE(p.successes, 0) AS successes, COALESCE(p.failures, 0) AS failures,
           COALESCE(v.coverage_team, 'Unassigned') AS coverage_team,
           COALESCE(v.open_opportunity, 0) AS open_opportunity
    FROM roster AS r
    LEFT JOIN campaign_by_workspace AS c USING (workspace_id)
    LEFT JOIN product_by_workspace AS p USING (workspace_id)
    LEFT JOIN coverage AS v USING (workspace_id)
    WHERE r.eligible = 1
)
SELECT *,
       CASE
           WHEN successes > 0 AND open_opportunity = 1 THEN 'Sales follow-up'
           WHEN successes > 0 THEN 'Monitor repeat usage'
           WHEN failures > 0 THEN 'Product: investigate failed attempt'
           WHEN clicks > 0 THEN 'Account team: offer a guided trial'
           ELSE 'No follow-up yet'
       END AS next_action
FROM signals
ORDER BY workspace_id;
