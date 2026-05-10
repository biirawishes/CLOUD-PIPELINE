import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import os

# ==============================
# DATABASE CONNECTION (FLAT STRUCTURE)
# ==============================
# Get the directory where dashboard.py is sitting
current_dir = os.path.dirname(os.path.abspath(__file__))

# Look for the DB in the exact same folder
db_path = os.path.join(current_dir, "patents.db")

# Page Config (Must be called before any other Streamlit commands)
st.set_page_config(page_title="Patent Intelligence Dashboard", layout="wide")

# Double check if it exists
if not os.path.exists(db_path):
    st.error(f"File not found: {db_path}")
    st.info("Check your GitHub repository to ensure 'patents.db' was uploaded.")
    st.stop()

engine = create_engine(f"sqlite:///{db_path}")

# ==============================
# HEADER
# ==============================
st.title(" Global Patent Intelligence Dashboard")

# ==============================
# LOAD DATA
# ==============================
patents = pd.read_sql("SELECT * FROM patents", engine)
inventors = pd.read_sql("SELECT * FROM inventors", engine)
companies = pd.read_sql("SELECT * FROM companies", engine)

# ==============================
# KPIs
# ==============================
total_patents = len(patents)
total_inventors = inventors['inventor_id'].nunique()
total_companies = companies['company_id'].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("Total Patents", total_patents)
col2.metric("Total Inventors", total_inventors)
col3.metric("Total Companies", total_companies)

# ==============================
# TOP INVENTORS
# ==============================
top_inventors = pd.read_sql("""
SELECT i.name, COUNT(*) as total
FROM relationships r
JOIN inventors i
ON r.inventor_id = i.inventor_id
GROUP BY i.name
ORDER BY total DESC
LIMIT 10
""", engine)

st.subheader(" Top Inventors")

st.dataframe(top_inventors)

fig1, ax1 = plt.subplots(figsize=(10,5))

ax1.bar(top_inventors['name'], top_inventors['total'])

plt.xticks(rotation=45)

st.pyplot(fig1)

# ==============================
# TOP COMPANIES
# ==============================
top_companies = pd.read_sql("""
SELECT c.name, COUNT(*) as total
FROM relationships r
JOIN companies c
ON r.company_id = c.company_id
GROUP BY c.name
ORDER BY total DESC
LIMIT 10
""", engine)

st.subheader(" Top Companies")

st.dataframe(top_companies)

fig2, ax2 = plt.subplots(figsize=(10,5))

ax2.bar(top_companies['name'], top_companies['total'])

plt.xticks(rotation=45)

st.pyplot(fig2)

# ==============================
# YEARLY TRENDS
# ==============================
year_trends = pd.read_sql("""
SELECT year, COUNT(*) as total
FROM patents
GROUP BY year
ORDER BY year
""", engine)

st.subheader("Patent Trends Over Time")

fig3, ax3 = plt.subplots(figsize=(10,5))

ax3.plot(year_trends['year'], year_trends['total'])

st.pyplot(fig3)

# ==============================
# RAW DATA
# ==============================
st.subheader(" Patent Data Sample")

st.dataframe(patents.head(20))