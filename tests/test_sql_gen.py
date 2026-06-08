# tests/test_sql_gen.py
import unittest
from database.schema              import SchemaManager
from nlp_engine.preprocessor      import TextPreprocessor
from nlp_engine.intent_classifier import IntentClassifier
from nlp_engine.entity_extractor  import EntityExtractor
from sql_generator.query_builder  import SQLQueryBuilder
from sql_generator.validator      import SQLValidator

class TestSQLGenerator(unittest.TestCase):

    def setUp(self):
        schema        = SchemaManager()
        preprocessor  = TextPreprocessor()
        classifier    = IntentClassifier()
        extractor     = EntityExtractor(schema)
        self.builder  = SQLQueryBuilder()
        self.validator = SQLValidator()
        self.schema   = schema

        self._pipe = lambda text: (
            self.builder.build(
                classifier.classify(text),
                extractor.extract(preprocessor.preprocess(text)),
                preprocessor.preprocess(text)
            )
        )

    def _validate(self, text):
        qr = self._pipe(text)
        v  = self.validator.validate(qr, self.schema)
        return qr, v

    # ── SELECT ───────────────────────────────────────
    def test_select_all(self):
        qr, v = self._validate("Show all employees")
        self.assertIn("SELECT", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    # ── COUNT ────────────────────────────────────────
    def test_count(self):
        qr, v = self._validate("How many employees are there?")
        self.assertIn("COUNT", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    # ── WHERE ────────────────────────────────────────
    def test_where_numeric(self):
        qr, v = self._validate(
            "Find employees with salary greater than 80000"
        )
        self.assertIn("WHERE", qr["query"].upper())
        self.assertIn("80000", qr["query"])
        self.assertTrue(v["is_valid"])

    def test_where_between(self):
        qr, v = self._validate(
            "Employees with age between 25 and 35"
        )
        self.assertIn("BETWEEN", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    # ── AGGREGATE ────────────────────────────────────
    def test_avg(self):
        qr, v = self._validate(
            "Average salary per department"
        )
        self.assertIn("AVG", qr["query"].upper())
        self.assertIn("GROUP BY", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    def test_max(self):
        qr, v = self._validate("Highest salary")
        self.assertIn("MAX", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    # ── ORDER BY ─────────────────────────────────────
    def test_order_by(self):
        qr, v = self._validate(
            "List employees sorted by salary descending"
        )
        self.assertIn("ORDER BY", qr["query"].upper())
        self.assertIn("DESC", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    # ── LIMIT ────────────────────────────────────────
    def test_limit(self):
        qr, v = self._validate("Top 5 employees by salary")
        self.assertIn("LIMIT 5", qr["query"].upper())
        self.assertTrue(v["is_valid"])

    # ── DISTINCT ─────────────────────────────────────
    def test_distinct(self):
        qr, v = self._validate("Show unique departments")
        self.assertIn("DISTINCT", qr["query"].upper())
        self.assertTrue(v["is_valid"])


if __name__ == '__main__':
    unittest.main()