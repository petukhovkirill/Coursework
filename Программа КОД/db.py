import sys
import psycopg2


def get_db_connection():
    try:
        conn = psycopg2.connect(
            dbname="PetukhovCoursework",
            user="user_09",
            password="password9",
            host="10.115.0.125",
            port="5432"
        )
        return conn
    except Exception as e:
        print(f"Не удалось подключиться к базе: {e}")
        sys.exit(1)


def _get_or_create_topic(cur, topic_name: str) -> int:
    topic_name = topic_name.strip()
    cur.execute("SELECT id FROM topics WHERE LOWER(name) = LOWER(%s)", (topic_name,))
    row = cur.fetchone()
    if row:
        return row[0]
    cur.execute("INSERT INTO topics (name) VALUES (%s) RETURNING id", (topic_name,))
    return cur.fetchone()[0]


def _get_or_create_step(cur, topic_id: int, step_number: int) -> int:
    cur.execute("SELECT id FROM topic_steps WHERE id_theme = %s AND number = %s", (topic_id, step_number))
    row = cur.fetchone()
    if row:
        return row[0]
    cur.execute("INSERT INTO topic_steps (id_theme, number) VALUES (%s, %s) RETURNING id", (topic_id, step_number))
    return cur.fetchone()[0]
