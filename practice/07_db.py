import psycopg
from dotenv import load_dotenv

def create_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS learners (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        """)

def main():
    load_dotenv() # load the .env variable

    with psycopg.connect() as conn:
        create_table(conn)


if __name__ == "__main__":
    main()