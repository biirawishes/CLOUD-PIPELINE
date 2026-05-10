import pandas as pd
import json
from sqlalchemy import create_engine
import os

# ==============================
# SETUP PATHS
# ==============================
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

output_dir = os.path.join(BASE_DIR, "outputs")
sql_dir = os.path.join(BASE_DIR, "sql")

os.makedirs(output_dir, exist_ok=True)

# ==============================
# 1. LOAD CLEAN DATA ONLY
# ==============================
patents = pd.read_csv(os.path.join(output_dir, "clean_patents.csv"))
inventors = pd.read_csv(os.path.join(output_dir, "clean_inventors.csv"))
companies = pd.read_csv(os.path.join(output_dir, "clean_companies.csv"))

# ==============================
# 2. CLEAN PATENTS
# ==============================
patents = pd.read_csv(os.path.join(output_dir, "clean_patents.csv"))

patents = patents[['patent_id', 'title', 'filing_date']].drop_duplicates()

patents['filing_date'] = pd.to_datetime(patents['filing_date'], errors='coerce')
patents['year'] = patents['filing_date'].dt.year

patents['abstract'] = "N/A"

# ==============================
# 3. CLEAN INVENTORS
# ==============================
inventors['name'] = inventors['name'].fillna("Unknown")
inventors['country'] = inventors['country'].fillna("Unknown")

inventors = inventors[['patent_id', 'inventor_id', 'name', 'country']]

# ==============================
# 4. CLEAN COMPANIES
# ==============================
companies = companies.rename(columns={
    'name': 'name'
})

companies = companies[['patent_id', 'company_id', 'name']].dropna()

# ==============================
# 5. RELATIONSHIPS
# ==============================
relationships = inventors.merge(companies, on='patent_id', how='inner')
relationships = relationships[['patent_id', 'inventor_id', 'company_id']].drop_duplicates()

# ==============================
# 6. DATABASE
# ==============================
db_path = os.path.join(BASE_DIR, "patents.db")
engine = create_engine(f"sqlite:///{db_path}")

patents.to_sql("patents", engine, if_exists="replace", index=False)
inventors.to_sql("inventors", engine, if_exists="replace", index=False)
companies.to_sql("companies", engine, if_exists="replace", index=False)
relationships.to_sql("relationships", engine, if_exists="replace", index=False)

# ==============================
# 7. ANALYSIS
# ==============================
top_inventors = pd.read_sql("""
SELECT name, COUNT(*) as total
FROM inventors
GROUP BY name
ORDER BY total DESC
LIMIT 10
""", engine)

top_companies = pd.read_sql("""
SELECT name, COUNT(*) as total
FROM companies
GROUP BY name
ORDER BY total DESC
LIMIT 10
""", engine)

country_trends = pd.read_sql("""
SELECT country, COUNT(*) as total
FROM inventors
GROUP BY country
ORDER BY total DESC
""", engine)

year_trends = pd.read_sql("""
SELECT year, COUNT(*) as total
FROM patents
GROUP BY year
ORDER BY year
""", engine)

# ==============================
# 8. EXPORT REPORTS
# ==============================
top_inventors.to_csv(os.path.join(output_dir, "top_inventors.csv"), index=False)
top_companies.to_csv(os.path.join(output_dir, "top_companies.csv"), index=False)
country_trends.to_csv(os.path.join(output_dir, "country_trends.csv"), index=False)

report = {
    "total_patents": int(len(patents)),
    "top_inventors": top_inventors.to_dict(orient="records"),
    "top_companies": top_companies.to_dict(orient="records"),
    "top_countries": country_trends.head(5).to_dict(orient="records")
}

with open(os.path.join(output_dir, "report.json"), "w") as f:
    json.dump(report, f, indent=4)

# ==============================
# 9. CONSOLE OUTPUT
# ==============================
print("========== PATENT REPORT ==========")
print(f"Total Patents: {len(patents)}\n")

print("Top Inventors:")
for i, row in top_inventors.iterrows():
    print(f"{i+1}. {row['name']} - {row['total']}")

print("\nTop Companies:")
for i, row in top_companies.iterrows():
    print(f"{i+1}. {row['name']} - {row['total']}")

print("\nTop Countries:")
for i, row in country_trends.head(5).iterrows():
    print(f"{i+1}. {row['country']} - {row['total']}")