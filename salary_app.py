"""Salary Analyzer.  Run: streamlit run salary_app.py"""
import pandas as pd
import streamlit as st

NUMBERS = ["min_experience", "avg_salary", "min_salary", "max_salary", "num_of_salaries"]
NEEDED = ["company_name", "job_title"] + NUMBERS


def to_number(column, units):
    """Turn text such as '7.8L' into a number. Unknown formats become blank."""
    text = column.astype(str).str.lower().str.replace(r"[^0-9a-z.]", "", regex=True)
    parts = text.str.extract(r"^(\d+\.?\d*)([a-z]*)$")
    return pd.to_numeric(parts[0], errors="coerce") * parts[1].map(units)


def clean(df):
    df = df.loc[:, ~df.columns.str.startswith("unnamed")].copy()
    salary_units = {"": 1, "l": 1, "cr": 100, "t": 0.01, "k": 0.01}  # result is in lakhs
    for col in ["avg_salary", "min_salary", "max_salary"]:
        df[col] = to_number(df[col], salary_units)
    df["num_of_salaries"] = to_number(df["num_of_salaries"], {"": 1, "k": 1000})
    df["min_experience"] = pd.to_numeric(df["min_experience"], errors="coerce")
    df = df.dropna(subset=["company_name", "job_title", "avg_salary", "num_of_salaries"])
    df = df[df["num_of_salaries"] > 0].drop_duplicates()
    return df.assign(job_title=df["job_title"].str.strip().str.title(),
                     company_name=df["company_name"].str.strip())


def weighted_salary(df, by):
    """Average salary per group, weighted by the number of salaries behind each row."""
    g = df.assign(total=df["avg_salary"] * df["num_of_salaries"]).groupby(by)
    out = g[["total", "num_of_salaries"]].sum()
    out["avg_salary_lakhs"] = (out["total"] / out["num_of_salaries"]).round(2)
    return out.drop(columns="total")


st.title("Salary Analyzer")
file = st.file_uploader("Upload your salary CSV (optional)", type="csv")
if not file:
    file = "Data_Science_Jobs_in_India.csv"

raw = pd.read_csv(file)
raw.columns = raw.columns.str.strip().str.lower()
missing = set(NEEDED) - set(raw.columns)
if missing:
    st.error(f"CSV is missing columns: {', '.join(sorted(missing))}")
    st.stop()
data = clean(raw)

search = st.text_input("Job title contains", "")
view = data[data["job_title"].str.contains(search, case=False, regex=False)]
if view.empty:
    st.warning("No matching job titles.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Rows", len(view))
b.metric("Companies", view["company_name"].nunique())
c.metric("Average salary (lakhs/year)",
         round((view["avg_salary"] * view["num_of_salaries"]).sum() / view["num_of_salaries"].sum(), 2))

st.subheader("Salary by minimum experience (lakhs/year)")
st.line_chart(weighted_salary(view.dropna(subset=["min_experience"]), "min_experience")["avg_salary_lakhs"])

st.subheader("Top 10 paying companies")
least = st.slider("Minimum salary records per company", 1, 50, 10)
companies = weighted_salary(view, "company_name")
companies = companies[companies["num_of_salaries"] >= least]
st.dataframe(companies.sort_values("avg_salary_lakhs", ascending=False).head(10))
