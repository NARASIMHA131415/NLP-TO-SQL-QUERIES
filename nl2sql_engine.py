# nl2sql_engine.py
from typing import Dict

from database.schema       import SchemaManager
from database.db_connector import DatabaseConnector
from nlp_engine.preprocessor      import TextPreprocessor
from nlp_engine.intent_classifier import IntentClassifier
from nlp_engine.entity_extractor  import EntityExtractor
from sql_generator.query_builder  import SQLQueryBuilder
from sql_generator.validator      import SQLValidator
from sql_generator.optimizer      import SQLOptimizer


class NL2SQLEngine:
    """
    Main engine that orchestrates Natural Language → SQL.

    Pipeline:
        1. Preprocess  → clean text, extract numbers/operations
        2. Classify    → detect SELECT / COUNT / AGG / …
        3. Extract     → tables, columns, conditions, ordering…
        4. Build       → construct raw SQL string
        5. Validate    → check safety & correctness
        6. Execute     → (optional) run against the database
    """

    def __init__(self, db_config: Dict = None):
        # Schema
        self.schema_manager = SchemaManager()

        # NLP pipeline
        self.preprocessor    = TextPreprocessor()
        self.classifier      = IntentClassifier()
        self.extractor       = EntityExtractor(self.schema_manager)

        # SQL pipeline
        self.query_builder = SQLQueryBuilder()
        self.validator     = SQLValidator()
        self.optimizer     = SQLOptimizer()

        # Database
        db_config = db_config or {}
        self.db = DatabaseConnector(
            db_type = db_config.get("db_type", "sqlite"),
            database= db_config.get("database", "company.db"),
            host    = db_config.get("host",     "localhost"),
            user    = db_config.get("user",     "root"),
            password= db_config.get("password", ""),
        )

    # ────────────────────────────────────────────────────────
    # Public API
    # ────────────────────────────────────────────────────────
    def convert(self, nl_query: str) -> Dict:
        """Convert natural language to SQL (no execution)."""
        result = {"input": nl_query, "steps": {}}

        # 1. Preprocess
        preprocessed = self.preprocessor.preprocess(nl_query)
        result["steps"]["preprocessing"] = preprocessed

        # 2. Classify intent
        intent_info = self.classifier.classify(nl_query)
        result["steps"]["intent_classification"] = {
            "primary_intent":     intent_info["primary_intent"].value,
            "aggregate_function": intent_info["aggregate_function"],
            "sub_intents":        intent_info["sub_intents"],
            "confidence":         intent_info["confidence"],
        }

        # 3. Extract entities
        entities = self.extractor.extract(preprocessed)
        result["steps"]["entity_extraction"] = entities

        # 4. Build SQL
        query_result = self.query_builder.build(
            intent_info, entities, preprocessed
        )
        result["steps"]["query_building"] = query_result

        # 5. Validate
        validation = self.validator.validate(
            query_result, self.schema_manager
        )
        result["steps"]["validation"] = validation

        # Summary
        result["sql_query"] = query_result["query"]
        result["is_valid"]  = validation["is_valid"]
        result["errors"]    = validation["errors"]
        result["warnings"]  = validation["warnings"]

        return result

    def convert_and_execute(self, nl_query: str) -> Dict:
        """Convert NL to SQL and execute against the database."""
        result = self.convert(nl_query)

        if result["is_valid"]:
            execution = self.db.execute_query(result["sql_query"])
        else:
            execution = {
                "success": False,
                "error":   "Query validation failed: "
                           + "; ".join(result["errors"])
            }

        result["execution"] = execution
        return result

    def setup_database(self):
        """Create and populate the sample database."""
        self.db.setup_sample_database()

    def test_connection(self):
        """Test the database connection."""
        return self.db.test_connection()

    def get_schema(self) -> Dict:
        """Return the current schema."""
        return self.schema_manager.schema