# database/db_connector.py
import sqlite3
from contextlib import contextmanager

class DatabaseConnector:
    def __init__(self, db_type="sqlite", **kwargs):
        self.db_type = db_type
        self.config = kwargs

    @contextmanager
    def get_connection(self):
        """Get database connection"""
        if self.db_type == "sqlite":
            conn = sqlite3.connect(
                self.config.get("database", "company.db")
            )
            conn.row_factory = sqlite3.Row
        elif self.db_type == "mysql":
            try:
                import mysql.connector
                conn = mysql.connector.connect(
                    host=self.config.get("host", "localhost"),
                    user=self.config.get("user", "root"),
                    password=self.config.get("password", ""),
                    database=self.config.get("database", "company")
                )
            except ImportError:
                raise ImportError(
                    "mysql-connector-python not installed. "
                    "Run: pip install mysql-connector-python"
                )
        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")

        try:
            yield conn
        finally:
            conn.close()

    def execute_query(self, query, params=None):
        """Execute SQL query and return results"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params or ())

                if query.strip().upper().startswith("SELECT"):
                    columns = [desc[0] for desc in cursor.description]
                    rows = cursor.fetchall()
                    return {
                        "success": True,
                        "columns": columns,
                        "rows": [dict(zip(columns, row)) for row in rows],
                        "row_count": len(rows)
                    }
                else:
                    conn.commit()
                    return {
                        "success": True,
                        "affected_rows": cursor.rowcount,
                        "message": "Query executed successfully"
                    }

            except Exception as e:
                return {
                    "success": False,
                    "error": str(e),
                    "query": query
                }

    def setup_sample_database(self):
        """Create and populate sample database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.executescript("""
                -- Create employees table
                CREATE TABLE IF NOT EXISTS employees (
                    emp_id    INTEGER PRIMARY KEY AUTOINCREMENT,
                    name      VARCHAR(100) NOT NULL,
                    age       INTEGER,
                    department VARCHAR(50),
                    salary    DECIMAL(10,2),
                    hire_date DATE,
                    manager_id INTEGER,
                    city      VARCHAR(50)
                );

                -- Create departments table
                CREATE TABLE IF NOT EXISTS departments (
                    dept_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    dept_name VARCHAR(50) NOT NULL,
                    budget    DECIMAL(15,2),
                    head_id   INTEGER
                );

                -- Create projects table
                CREATE TABLE IF NOT EXISTS projects (
                    project_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name VARCHAR(100),
                    start_date   DATE,
                    end_date     DATE,
                    dept_id      INTEGER,
                    budget       DECIMAL(12,2)
                );

                -- Insert employees
                INSERT OR IGNORE INTO employees
                (emp_id, name, age, department,
                 salary, hire_date, manager_id, city)
                VALUES
                (1,  'John Smith',     35, 'Engineering',
                     85000, '2020-01-15', NULL, 'New York'),
                (2,  'Jane Doe',       28, 'Marketing',
                     65000, '2021-03-20', 1, 'Los Angeles'),
                (3,  'Bob Johnson',    42, 'Engineering',
                     95000, '2018-07-10', 1, 'New York'),
                (4,  'Alice Williams', 31, 'HR',
                     70000, '2019-11-05', 1, 'Chicago'),
                (5,  'Charlie Brown',  38, 'Engineering',
                     90000, '2017-05-22', 3, 'San Francisco'),
                (6,  'Diana Ross',     26, 'Marketing',
                     55000, '2022-01-10', 2, 'Los Angeles'),
                (7,  'Eve Davis',      45, 'Finance',
                    105000, '2015-09-01', NULL, 'New York'),
                (8,  'Frank Miller',   33, 'HR',
                     72000, '2020-06-15', 4, 'Chicago'),
                (9,  'Grace Lee',      29, 'Engineering',
                     82000, '2021-08-20', 3, 'San Francisco'),
                (10, 'Henry Wilson',   50, 'Finance',
                    115000, '2012-03-10', 7, 'New York');

                -- Insert departments
                INSERT OR IGNORE INTO departments
                (dept_id, dept_name, budget, head_id)
                VALUES
                (1, 'Engineering', 500000, 1),
                (2, 'Marketing',   200000, 2),
                (3, 'HR',          150000, 4),
                (4, 'Finance',     300000, 7);

                -- Insert projects
                INSERT OR IGNORE INTO projects
                (project_id, project_name, start_date,
                 end_date, dept_id, budget)
                VALUES
                (1, 'Project Alpha', '2023-01-01',
                    '2023-12-31', 1, 100000),
                (2, 'Project Beta',  '2023-03-15',
                    '2023-09-30', 2,  50000),
                (3, 'Project Gamma', '2023-06-01',
                    '2024-06-01', 1, 200000);
            """)
            conn.commit()
            print("✅ Sample database created successfully!")

    def test_connection(self):
        """Test database connection"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                print("✅ Database connection successful!")
                return True
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            return False