# Salary Analyzer

A Streamlit app that explores a Kaggle dataset of data science salaries in India.

Live app: https://salary-analyzer-ufhhgwh5gftakmtyee6agp.streamlit.app

Data source: https://www.kaggle.com/datasets/madhurpant/data-science-jobs-in-india

## Findings
- 1,602 records from 642 companies; weighted average salary of 9.69 lakhs a year.
- Average pay rises from about 6.5 lakhs (0 years) to about 22 lakhs (7 years).
- Among companies with 10+ salary records, Microsoft has the highest average (about 35 lakhs).

## Limitations
Some experience levels probably have very few records. Company averages mix different job titles.

## Run it
```
pip install -r requirements.txt
streamlit run salary_app.py
```
