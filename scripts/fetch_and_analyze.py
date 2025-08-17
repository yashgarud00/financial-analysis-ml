import pandas as pd
import requests
import sqlalchemy
from sqlalchemy import create_engine, text
import os

# DB config
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'ml')
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

API_BASE = 'https://bluemutualfund.in/server/api/company.php'
API_KEY = 'ghfkffu6378382826hhdjgk-'

# Read company IDs from Excel
excel_path = os.path.join(os.path.dirname(__file__), 'company_id.xlsx')
df_ids = pd.read_excel(excel_path)
company_ids = df_ids.iloc[:,0].dropna().tolist()

# Helper: ML logic for pros/cons
THRESHOLD = 10.0
METRICS = [
    ('compounded_sales_growth', 'Sales Growth (5Y)'),
    ('compounded_profit_growth', 'Profit Growth (5Y)'),
    ('roe', 'ROE (3Y)'),
    ('stock_price_cagr', 'Stock Price CAGR (5Y)')
]

def extract_percent(val):
    if not isinstance(val, str):
        return None
    import re
    match = re.search(r'(-?\d+(?:\.\d+)?)%', val.replace(' ', ''))
    return float(match.group(1)) if match else None

def analyze_metrics(row):
    pros, cons = [], []
    for key, label in METRICS:
        percent = extract_percent(row.get(key, ''))
        if percent is not None:
            if percent > THRESHOLD:
                pros.append(f"{label}: {percent}%")
            elif percent < THRESHOLD:
                cons.append(f"{label}: {percent}%")
    return pros[:3], cons[:3]

# Fetch, analyze, and store
for cid in company_ids:
    params = {'id': cid, 'api_key': API_KEY}
    try:
        resp = requests.get(API_BASE, params=params, timeout=10)
        data = resp.json()
        # Example: adapt to actual API response structure
        row = {
            'company_id': cid,
            'compounded_sales_growth': data.get('compounded_sales_growth', ''),
            'compounded_profit_growth': data.get('compounded_profit_growth', ''),
            'stock_price_cagr': data.get('stock_price_cagr', ''),
            'roe': data.get('roe', '')
        }
        pros, cons = analyze_metrics(row)
        # Insert into DB
        with engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO analysis (company_id, compounded_sales_growth, compounded_profit_growth, stock_price_cagr, roe, pros, cons)
                VALUES (:company_id, :compounded_sales_growth, :compounded_profit_growth, :stock_price_cagr, :roe, :pros, :cons)
                ON DUPLICATE KEY UPDATE
                    compounded_sales_growth=VALUES(compounded_sales_growth),
                    compounded_profit_growth=VALUES(compounded_profit_growth),
                    stock_price_cagr=VALUES(stock_price_cagr),
                    roe=VALUES(roe),
                    pros=VALUES(pros),
                    cons=VALUES(cons)
            """), {
                'company_id': row['company_id'],
                'compounded_sales_growth': row['compounded_sales_growth'],
                'compounded_profit_growth': row['compounded_profit_growth'],
                'stock_price_cagr': row['stock_price_cagr'],
                'roe': row['roe'],
                'pros': ';'.join(pros),
                'cons': ';'.join(cons)
            })
        print(f"Processed {cid}: Pros={pros}, Cons={cons}")
    except Exception as e:
        print(f"Error processing {cid}: {e}")
