import os
from flask import Flask, render_template
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

app = Flask(__name__)

# Database config
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'ml')

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

@app.route('/')
def index():
    session = Session()
    query = text("""
        SELECT a.company_id, a.compounded_sales_growth, a.compounded_profit_growth, a.stock_price_cagr, a.roe, a.pros, a.cons
        FROM analysis a
    """)
    results = []
    for row in session.execute(query):
        results.append({
            'company_id': row.company_id,
            'compounded_sales_growth': row.compounded_sales_growth,
            'compounded_profit_growth': row.compounded_profit_growth,
            'stock_price_cagr': row.stock_price_cagr,
            'roe': row.roe,
            'pros': row.pros.split(';') if row.pros else [],
            'cons': row.cons.split(';') if row.cons else []
        })
    session.close()
    return render_template('index.html', results=results)

if __name__ == '__main__':
    app.run(debug=True)
