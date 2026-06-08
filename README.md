# NL2SQL - Natural Language to SQL Query System

Convert plain English questions into SQL queries automatically.

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# 4. Open browser
http://localhost:5000






```pipeline```

User Input
    ↓
1. PREPROCESSING
   - Convert to lowercase
   - Remove punctuation
   - Normalize numbers (five → 5)
   - Extract tokens

    ↓
2. INTENT CLASSIFICATION
   - Detect: SELECT / COUNT / AVG / SUM / MAX / MIN
   - Detect sub-intents: WHERE / ORDER BY / GROUP BY / LIMIT

    ↓
3. ENTITY EXTRACTION
   - Find table names
   - Find column names
   - Find conditions (salary > 80000)
   - Find ordering, grouping, limit

    ↓
4. SQL QUERY BUILDING
   - Build SELECT clause
   - Build FROM clause
   - Build WHERE clause
   - Build GROUP BY / ORDER BY / LIMIT

    ↓
5. VALIDATION
   - Check dangerous patterns
   - Check unknown tables
   - Check safety

    ↓
6. EXECUTION (Optional)
   - Run against SQLite / MySQL
   - Return results as JSON