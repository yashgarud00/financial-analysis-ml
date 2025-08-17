# Machine Learning Financial Analysis System

## Project Overview
This project fetches financial data for Nifty100 companies, analyzes it using simple ML logic, stores results in a MySQL database, and displays them on a Flask web interface.

## Setup Instructions

### 1. Database Setup
- Install MySQL and create a database named `ml`.
- Run the SQL script in `db/ml.sql` to create tables and insert sample data.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Prepare Company IDs
- Add company IDs to `scripts/company_id.xlsx` (sample provided).

### 4. Run Backend Script
```bash
python scripts/fetch_and_analyze.py
```

### 5. Start Flask Server
```bash
python app/app.py
```

### 6. View Results
- Open your browser and go to `http://localhost:5000` to view the analysis table.

## File Structure
- `app/` - Flask web app
- `scripts/` - Data fetching and analysis scripts
- `db/` - SQL schema and sample data
- `requirements.txt` - Python dependencies
- `README.md` - Project instructions
