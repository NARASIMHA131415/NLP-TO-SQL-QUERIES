# app.py
from flask import Flask, render_template, request, jsonify
from nl2sql_engine import NL2SQLEngine

app    = Flask(__name__)
engine = NL2SQLEngine()

# Initialise sample database on startup
engine.setup_database()

# ──────────────────────────────────────────────────────────────
# Routes
# ──────────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Serve the main UI page."""
    return render_template('index.html')


@app.route('/api/convert', methods=['POST'])
def convert():
    """Convert natural language → SQL (no execution)."""
    data     = request.get_json() or {}
    question = data.get('question', '').strip()

    if not question:
        return jsonify({"error": "No question provided"}), 400

    result = engine.convert(question)
    return jsonify(result)


@app.route('/api/execute', methods=['POST'])
def execute():
    """Convert natural language → SQL and execute it."""
    data     = request.get_json() or {}
    question = data.get('question', '').strip()

    if not question:
        return jsonify({"error": "No question provided"}), 400

    result = engine.convert_and_execute(question)
    return jsonify(result)


@app.route('/api/schema', methods=['GET'])
def get_schema():
    """Return the database schema."""
    return jsonify(engine.get_schema())


@app.route('/api/examples', methods=['GET'])
def get_examples():
    """Return example natural language queries."""
    examples = [
        "Show all employees",
        "How many employees are there?",
        "Find employees with salary greater than 80000",
        "What is the average salary per department?",
        "Show the highest salary in Engineering",
        "List top 5 employees by salary descending",
        "Count employees in each city",
        "Show names and salaries of employees in New York",
        "What is the total salary of all employees?",
        "Find employees between age 25 and 35",
        "Show distinct departments",
        "Who earns the most?",
        "What is the minimum salary?",
        "List employees sorted by hire date ascending",
    ]
    return jsonify({"examples": examples})


# ──────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5000)