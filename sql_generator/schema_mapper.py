# sql_generator/schema_mapper.py
from database.schema import SchemaManager

class SchemaMapper:
    """Map natural language terms to schema elements"""

    def __init__(self, schema_manager: SchemaManager):
        self.schema = schema_manager

    def map_to_table(self, term: str) -> str:
        """Map a term to a table name"""
        return self.schema.resolve_table(term)

    def map_to_column(self, term: str):
        """Map a term to (table, column)"""
        return self.schema.resolve_column(term)

    def get_join_condition(self, table1: str, table2: str) -> str:
        """Get JOIN condition between two tables"""
        join_map = {
            ("employees",   "departments"): (
                "employees.department = departments.dept_name"
            ),
            ("projects",    "departments"): (
                "projects.dept_id = departments.dept_id"
            ),
            ("employees",   "projects"):    (
                "employees.emp_id = projects.dept_id"
            ),
        }
        key = tuple(sorted([table1, table2]))
        return join_map.get(key, "")

    def suggest_columns(self, table: str) -> list:
        """Suggest common columns for a table"""
        return self.schema.get_columns(table)