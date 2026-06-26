from sqlalchemy import create_engine, text
import pandas as pd

url = "postgresql+psycopg2://postgres:postgres@localhost:5432/unicorns"

engine = create_engine(url)

query = """
WITH top_industries AS (
    SELECT
        i.industry,
        COUNT(*)
    FROM industries AS i
    INNER JOIN dates AS d
        ON i.company_id = d.company_id
    WHERE EXTRACT(year FROM d.date_joined) IN (2019, 2020, 2021)
    GROUP BY industry
    ORDER BY COUNT(*) DESC
    LIMIT 3
),

yearly_rankings AS (
    SELECT
        COUNT(*) AS num_unicorns,
        i.industry,
        EXTRACT(year FROM d.date_joined) AS year,
        AVG(f.valuation) AS average_valuation
    FROM industries AS i
    INNER JOIN dates AS d
        ON i.company_id = d.company_id
    INNER JOIN funding AS f
        ON d.company_id = f.company_id
    GROUP BY industry, year
)

SELECT
    industry,
    year,
    num_unicorns,
    ROUND(AVG(average_valuation / 1000000000), 2) AS average_valuation_billions
FROM yearly_rankings
WHERE year IN (2019, 2020, 2021)
  AND industry IN (
      SELECT industry
      FROM top_industries
  )
GROUP BY industry, num_unicorns, year
ORDER BY year DESC, num_unicorns DESC;
"""

df = pd.read_sql(text(query), engine)

print(df.head())