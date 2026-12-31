SELECT season, workingday, hr, COUNT(*) AS n, AVG(cnt) AS mean_count
FROM demand
GROUP BY season, workingday, hr
ORDER BY season, workingday, hr;
