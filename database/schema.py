# database/schema.py

DATABASE_SCHEMA = {
    "employees": {
        "columns": {
            "emp_id": {
                "type": "INT",
                "primary_key": True,
                "aliases": ["id", "employee id", "emp id"]
            },
            "name": {
                "type": "VARCHAR(100)",
                "aliases": ["employee name", "worker name",
                            "full name", "person"]
            },
            "age": {
                "type": "INT",
                "aliases": ["years old", "years", "how old"]
            },
            "department": {
                "type": "VARCHAR(50)",
                "aliases": ["dept", "division", "team",
                            "department name", "section"]
            },
            "salary": {
                "type": "DECIMAL(10,2)",
                "aliases": ["pay", "income", "wage",
                            "earnings", "compensation", "payment"]
            },
            "hire_date": {
                "type": "DATE",
                "aliases": ["joining date", "start date",
                            "joined", "hired", "date joined"]
            },
            "manager_id": {
                "type": "INT",
                "aliases": ["boss", "supervisor",
                            "manager", "reports to"]
            },
            "city": {
                "type": "VARCHAR(50)",
                "aliases": ["location", "place", "town",
                            "area", "region", "where"]
            }
        },
        "aliases": [
            "workers", "staff", "employee",
            "people", "persons", "team members"
        ]
    },
    "departments": {
        "columns": {
            "dept_id": {
                "type": "INT",
                "primary_key": True,
                "aliases": ["department id", "dept id"]
            },
            "dept_name": {
                "type": "VARCHAR(50)",
                "aliases": ["department name", "division name",
                            "dept name", "name"]
            },
            "budget": {
                "type": "DECIMAL(15,2)",
                "aliases": ["funds", "money",
                            "allocation", "spending"]
            },
            "head_id": {
                "type": "INT",
                "aliases": ["department head", "head",
                            "leader", "chief", "director"]
            }
        },
        "aliases": [
            "department", "divisions",
            "teams", "sections", "groups"
        ]
    },
    "projects": {
        "columns": {
            "project_id": {
                "type": "INT",
                "primary_key": True,
                "aliases": ["project id", "proj id"]
            },
            "project_name": {
                "type": "VARCHAR(100)",
                "aliases": ["project", "name",
                            "project title", "task name"]
            },
            "start_date": {
                "type": "DATE",
                "aliases": ["begin date", "start",
                            "started", "begin", "commenced"]
            },
            "end_date": {
                "type": "DATE",
                "aliases": ["finish date", "deadline",
                            "due date", "end", "completion"]
            },
            "dept_id": {
                "type": "INT",
                "aliases": ["department", "dept",
                            "assigned to", "team"]
            },
            "budget": {
                "type": "DECIMAL(12,2)",
                "aliases": ["cost", "funds", "money",
                            "spending", "allocation"]
            }
        },
        "aliases": [
            "project", "assignments",
            "tasks", "work", "initiatives"
        ]
    }
}


class SchemaManager:
    def __init__(self, schema=None):
        self.schema = schema or DATABASE_SCHEMA
        self._build_lookup_maps()

    def _build_lookup_maps(self):
        """Build reverse lookup maps for aliases"""
        self.table_alias_map = {}
        self.column_alias_map = {}

        for table_name, table_info in self.schema.items():
            # Map table name itself
            self.table_alias_map[table_name.lower()] = table_name

            # Map table aliases
            for alias in table_info.get("aliases", []):
                self.table_alias_map[alias.lower()] = table_name

            # Map column names and aliases
            for col_name, col_info in table_info["columns"].items():
                self.column_alias_map[col_name.lower()] = (
                    table_name, col_name
                )
                for alias in col_info.get("aliases", []):
                    self.column_alias_map[alias.lower()] = (
                        table_name, col_name
                    )

    def resolve_table(self, text):
        """Resolve natural language table reference"""
        return self.table_alias_map.get(text.lower().strip())

    def resolve_column(self, text):
        """Resolve natural language column reference"""
        return self.column_alias_map.get(text.lower().strip())

    def get_all_tables(self):
        """Get list of all table names"""
        return list(self.schema.keys())

    def get_columns(self, table_name):
        """Get all columns for a table"""
        if table_name in self.schema:
            return list(self.schema[table_name]["columns"].keys())
        return []

    def get_table_info(self, table_name):
        """Get full table information"""
        return self.schema.get(table_name, {})

    def get_column_type(self, table_name, col_name):
        """Get column data type"""
        try:
            return self.schema[table_name]["columns"][col_name]["type"]
        except KeyError:
            return None

    def print_schema(self):
        """Print schema in readable format"""
        print("\n========== DATABASE SCHEMA ==========")
        for table, info in self.schema.items():
            print(f"\nTable: {table.upper()}")
            print("-" * 30)
            for col, col_info in info["columns"].items():
                pk = " [PK]" if col_info.get("primary_key") else ""
                print(f"  {col}: {col_info['type']}{pk}")
        print("=" * 38)