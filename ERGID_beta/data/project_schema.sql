-- Database schema for ERGID_beta/data contracts and investment decisions
-- Compatible with SQLite, easy to adapt to PostgreSQL/MySQL


CREATE TABLE contract_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contract_id TEXT UNIQUE,
    contract_type_id INTEGER,
    project_name TEXT,
    short_name TEXT,
    sign_date DATE,
    scope TEXT,
    value INTEGER,
    value_text TEXT,
    progress TEXT,
    start_date DATE,
    end_date DATE,
    launch_date DATE,
    director TEXT,
    manager TEXT,
    investment_source TEXT,
    kpi TEXT,
    notes TEXT,
    FOREIGN KEY(contract_type_id) REFERENCES contract_types(id)
);

CREATE TABLE project_resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    name TEXT,
    role TEXT,
    position TEXT,
    responsibility TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE project_benefits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    benefit TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE project_applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    application TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE project_risks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    risk TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE project_commitments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    commitment TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE project_products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    product_name TEXT,
    description TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

-- Add more tables as needed for system architecture, progress details, etc.
