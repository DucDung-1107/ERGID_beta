import sqlite3

schema_path = r'ERGID_beta/schema/project_schema.sql'
db_path = r'ERGID_beta/ergid.db'

with open(schema_path, 'r', encoding='utf-8') as f:
    schema_sql = f.read()

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Chia các câu lệnh theo dấu chấm phẩy, loại bỏ dòng trống
statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
for stmt in statements:
    cursor.execute(stmt)

conn.commit()
conn.close()

print('Đã khởi tạo database ERGID_beta/ergid.db theo schema.')
