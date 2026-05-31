import pymysql
import os

DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '111111'
DB_NAME = 'campus_market'

SQL_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sql', 'campus_market.sql')

def init_database():
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            charset='utf8mb4'
        )
        
        with conn.cursor() as cursor:
            cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
            cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.execute(f"USE {DB_NAME}")
            
            with open(SQL_FILE, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            statements = []
            current_statement = []
            in_comment = False
            
            for line in sql_content.split('\n'):
                line = line.strip()
                
                if not line or line.startswith('--'):
                    continue
                
                if line.startswith('/*'):
                    in_comment = True
                    continue
                if '*/' in line:
                    in_comment = False
                    continue
                if in_comment:
                    continue
                
                current_statement.append(line)
                
                if line.endswith(';'):
                    statement = ' '.join(current_statement)
                    if statement.strip():
                        statements.append(statement)
                    current_statement = []
            
            for stmt in statements:
                if stmt.strip():
                    try:
                        cursor.execute(stmt)
                    except Exception as e:
                        print(f"Warning executing statement: {e}")
                        print(f"Statement: {stmt[:100]}...")
            
            conn.commit()
            print("Database initialized successfully!")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    init_database()
