# tests/test_nlp.py
import unittest
from nlp_engine.preprocessor      import TextPreprocessor
from nlp_engine.intent_classifier import IntentClassifier, QueryIntent

class TestPreprocessor(unittest.TestCase):

    def setUp(self):
        self.preprocessor = TextPreprocessor()

    def test_basic_cleaning(self):
        result = self.preprocessor.preprocess("Show ALL employees!")
        self.assertEqual(result["cleaned"],
                         "show all employees ")

    def test_number_extraction(self):
        result = self.preprocessor.preprocess(
            "salary greater than 80000"
        )
        self.assertIn(80000.0, result["detected_numbers"])

    def test_number_word_normalisation(self):
        result = self.preprocessor.preprocess(
            "top ten employees"
        )
        self.assertIn("10", result["cleaned"])

    def test_comparison_extraction(self):
        result = self.preprocessor.preprocess(
            "salary greater than 50000"
        )
        ops = [c["operator"] for c in result["detected_comparisons"]]
        self.assertIn(">", ops)


class TestIntentClassifier(unittest.TestCase):

    def setUp(self):
        self.classifier = IntentClassifier()

    def test_select_intent(self):
        r = self.classifier.classify("Show all employees")
        self.assertEqual(r["primary_intent"], QueryIntent.SELECT)

    def test_count_intent(self):
        r = self.classifier.classify("How many employees are there?")
        self.assertEqual(r["primary_intent"], QueryIntent.COUNT)

    def test_aggregate_avg(self):
        r = self.classifier.classify("Average salary of employees")
        self.assertEqual(r["primary_intent"], QueryIntent.AGGREGATE)
        self.assertEqual(r["aggregate_function"], "AVG")

    def test_aggregate_max(self):
        r = self.classifier.classify("Highest salary")
        self.assertEqual(r["primary_intent"], QueryIntent.AGGREGATE)
        self.assertEqual(r["aggregate_function"], "MAX")

    def test_sub_intent_ordering(self):
        r = self.classifier.classify("Sort employees by salary")
        self.assertTrue(r["sub_intents"]["has_ordering"])

    def test_sub_intent_grouping(self):
        r = self.classifier.classify(
            "Count employees per department"
        )
        self.assertTrue(r["sub_intents"]["has_grouping"])

    def test_sub_intent_distinct(self):
        r = self.classifier.classify("Show unique departments")
        self.assertTrue(r["sub_intents"]["has_distinct"])


if __name__ == '__main__':
    unittest.main()