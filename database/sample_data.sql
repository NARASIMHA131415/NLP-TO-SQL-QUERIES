-- sample_data.sql
-- Sample data for NL2SQL project

-- =============================================
-- CREATE TABLES
-- =============================================

CREATE TABLE IF NOT EXISTS employees (
    emp_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name        VARCHAR(100) NOT NULL,
    age         INTEGER,
    department  VARCHAR(50),
    salary      DECIMAL(10,2),
    hire_date   DATE,
    manager_id  INTEGER,
    city        VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS departments (
    dept_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name   VARCHAR(50) NOT NULL,
    budget      DECIMAL(15,2),
    head_id     INTEGER
);

CREATE TABLE IF NOT EXISTS projects (
    project_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name VARCHAR(100),
    start_date   DATE,
    end_date     DATE,
    dept_id      INTEGER,
    budget       DECIMAL(12,2)
);

-- =============================================
-- INSERT SAMPLE DATA
-- =============================================

INSERT INTO employees
(name, age, department, salary, hire_date, manager_id, city)
VALUES
('John Smith',     35, 'Engineering', 85000.00, '2020-01-15', NULL, 'New York'),
('Jane Doe',       28, 'Marketing',   65000.00, '2021-03-20',    1, 'Los Angeles'),
('Bob Johnson',    42, 'Engineering', 95000.00, '2018-07-10',    1, 'New York'),
('Alice Williams', 31, 'HR',          70000.00, '2019-11-05',    1, 'Chicago'),
('Charlie Brown',  38, 'Engineering', 90000.00, '2017-05-22',    3, 'San Francisco'),
('Diana Ross',     26, 'Marketing',   55000.00, '2022-01-10',    2, 'Los Angeles'),
('Eve Davis',      45, 'Finance',    105000.00, '2015-09-01', NULL, 'New York'),
('Frank Miller',   33, 'HR',          72000.00, '2020-06-15',    4, 'Chicago'),
('Grace Lee',      29, 'Engineering', 82000.00, '2021-08-20',    3, 'San Francisco'),
('Henry Wilson',   50, 'Finance',    115000.00, '2012-03-10',    7, 'New York');

INSERT INTO departments
(dept_name, budget, head_id)
VALUES
('Engineering', 500000.00, 1),
('Marketing',   200000.00, 2),
('HR',          150000.00, 4),
('Finance',     300000.00, 7);

INSERT INTO projects
(project_name, start_date, end_date, dept_id, budget)
VALUES
('Project Alpha', '2023-01-01', '2023-12-31', 1, 100000.00),
('Project Beta',  '2023-03-15', '2023-09-30', 2,  50000.00),
('Project Gamma', '2023-06-01', '2024-06-01', 1, 200000.00);