-- 1. Top 5 Products by Revenue
SELECT product_name, revenue, revenue_rank
FROM (
    SELECT 
        p.product_name,
        SUM(f.total) AS revenue,
        DENSE_RANK() OVER (ORDER BY SUM(f.total) DESC) AS revenue_rank
    FROM retail_fact_sales f
    JOIN dim_product p 
        ON f.sk_product_id = p.sk_product_id
    GROUP BY p.product_name
) t
WHERE revenue_rank <= 5
ORDER BY revenue_rank, revenue DESC; 
-------------------------------------------------------------------------------
 #2. Monthly Revenue Trend
SELECT 
    d.year,
    d.month_name,
    SUM(f.total) AS revenue
FROM retail_fact_sales f
JOIN date_dim d 
    ON f.sk_date_id = d.sk_date_id
GROUP BY d.year, d.month_name, d.month
ORDER BY d.year, d.month;

##3. Revenue by Store & State
SELECT 
    s.store_name,
    s.location,
    SUM(f.total) AS revenue
FROM retail_fact_sales f
JOIN dim_store s 
    ON f.sk_store_id = s.sk_store_id
GROUP BY s.store_name, s.location
ORDER BY revenue DESC;

#4. Customer Age Group Contribution
SELECT 
    CASE 
        WHEN age < 18 THEN 'Under 18'
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 45 THEN '36-45'
        WHEN age BETWEEN 46 AND 60 THEN '46-60'
        ELSE '60+'
    END AS age_group,
    SUM(f.total) AS revenue
FROM retail_fact_sales f
JOIN dim_customer c 
    ON f.sk_customer_id = c.sk_customer_id
GROUP BY age_group
ORDER BY revenue DESC;



