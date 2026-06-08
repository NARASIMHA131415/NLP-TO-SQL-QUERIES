# tests/test_nl2sql.py
import unittest
from nl2sql_engine import NL2SQLEngine

class TestNL2SQLEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = NL2SQLEngine()
        cls.engine.setup_database()

    # ── Convert (no execution) ────────────────────────
    def test_convert_returns_sql(self):
        r = self.engine.convert("Show all employees")
        self.assertIn("sql_query", r)
        self.assertTrue(len(r["sql_query"]) > 5)

    def test_convert_valid_flag(self):
        r = self.engine.convert("Show all employees")
        self.assertTrue(r["is_valid"])

    def test_convert_steps_present(self):
        r = self.engine.convert("Show all employees")
        for step in [
            "preprocessing", "intent_classification",
            "entity_extraction", "query_building", "validation"
        ]:
            self.assertIn(step, r["steps"])

    # ── SQL correctness ───────────────────────────────
    def test_select_all(self):
        r = self.engine.convert("Show all employees")
        q = r["sql_query"].upper()
        self.assertIn("SELECT", q)
        self.assertIn("EMPLOYEES", q)

    def test_count_query(self):
        r = self.engine.convert("How many employees are there?")
        self.assertIn("COUNT", r["sql_query"].upper())

    def test_where_condition(self):
        r = self.engine.convert(
            "Find employees with salary greater than 80000"
        )
        self.assertIn("WHERE", r["sql_query"].upper())
        self.assertIn("80000", r["sql_query"])

    def test_aggregate_avg(self):
        r = self.engine.convert(
            "What is the average salary per department?"
        )
        q = r["sql_query"].upper()
        self.assertIn("AVG",      q)
        self.assertIn("GROUP BY", q)

    def test_order_by(self):
        r = self.engine.convert(
            "List employees sorted by salary descending"
        )
        q = r["sql_query"].upper()
        self.assertIn("ORDER BY", q)
        self.assertIn("DESC",     q)

    def test_limit(self):
        r = self.engine.convert("Show top 5 employees by salary")
        self.assertIn("LIMIT 5", r["sql_query"].upper())

    def test_between(self):
        r = self.engine.convert(
            "Find employees with salary between 60000 and 90000"
        )
        self.assertIn("BETWEEN", r["sql_query"].upper())

    def test_distinct(self):
        r = self.engine.convert("Show unique departments")
        self.assertIn("DISTINCT", r["sql_query"].upper())

    # ── Execute ───────────────────────────────────────
    def test_execute_success(self):
        r = self.engine.convert_and_execute("Show all employees")
        self.assertIn("execution", r)
        self.assertTrue(r["execution"]["success"])

    def test_execute_row_count(self):
        r = self.engine.convert_and_execute("Show all employees")
        self.assertGreater(r["execution"]["row_count"], 0)

    def test_execute_columns_present(self):
        r = self.engine.convert_and_execute("Show all employees")
        self.assertIn("columns", r["execution"])

    def test_count_execution(self):
        r = self.engine.convert_and_execute(
            "How many employees are there?"
        )
        rows = r["execution"]["rows"]
        self.assertEqual(len(rows), 1)
        self.assertIn("count", rows[0])

    def test_filtered_results(self):
        r = self.engine.convert_and_execute(
            "Find employees with salary greater than 100000"
        )
        rows = r["execution"]["rows"]
        for row in rows:
            self.assertGreater(float(row["salary"]), 100000)


if __name__ == '__main__':
    unittest.main()