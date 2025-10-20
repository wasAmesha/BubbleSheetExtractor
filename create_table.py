import psycopg2
from dotenv import load_dotenv
import os

# Load database credentials from .env
load_dotenv()

def create_table():
    try:
        # Connect to the PostgreSQL database
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )
        cur = conn.cursor()

        # SQL to create the table
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS student_answers (
            id SERIAL PRIMARY KEY,
            exam_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            question_number INT NOT NULL,
            selected_option TEXT,
            UNIQUE(exam_id, student_id, question_number)
        );
        """

        cur.execute(create_table_sql)
        conn.commit()

        print("✅ Table 'student_answers' created successfully (if not already present).")
        
        cur.close()
        conn.close()
    except Exception as e:
        print("❌ Error creating table:", e)

if __name__ == "__main__":
    create_table()