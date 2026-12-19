SELECT year, sales, sales / LAG(sales) OVER (ORDER BY year) - 1 AS growth,
       (ebit + da) / sales AS margin, capex / sales AS intensity,
       cfo - capex AS cash_after_capex
FROM history
