SELECT d.month, p.department, sum(f.amount) AS sales
FROM mart.fact_sales AS f
JOIN mart.dim_day AS d ON d.day = f.day
JOIN mart.dim_product AS p ON p.product_key = f.product_key
GROUP BY d.month, p.department
ORDER BY month, department;