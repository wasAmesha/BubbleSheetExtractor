import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

def insert_answers(exam_id, student_id, answers):
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    cur = conn.cursor()
    
    for answer in answers:
        cur.execute(
            "INSERT INTO student_answers (exam_id, student_id, question_number, selected_option) VALUES (%s, %s, %s, %s) ON CONFLICT (exam_id, student_id, question_number) DO NOTHING",
            (exam_id, student_id, answer['question_number'], answer['selected_option'])
        )
    
    conn.commit()
    cur.close()
    conn.close()
