import os
from faker import Faker
from contextlib import contextmanager
import psycopg2
import time
import random

# Отримуємо налаштування з файлу конфігурації
DB_NAME = os.environ.get("POSTGRES_DB", "postgres")
DB_USER = os.environ.get("POSTGRES_USER", "postgres")
DB_PASS = os.environ.get("POSTGRES_PASSWORD", "mysecretpassword")
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")

NUMBER_OF_USERS = 10
NUMBER_OF_TASKS = 50
fake = Faker()

@contextmanager
def get_connection():
    '''Контекстний менеджер для підключення до бази даних'''
    conn = None
    retries = 5
    delay = 2
    while retries > 0:
        try:
            conn = psycopg2.connect(
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASS,
                host=DB_HOST,
                port=DB_PORT
            )
            print("Підключення до бази даних встановлено")
            yield conn
            break
        except psycopg2.OperationalError as e:
            print(f"Помилка підключення до БД: {e}. Спроба ще раз через {delay} сек...")
            retries -= 1
            time.sleep(delay)
        except psycopg2.DatabaseError as e:
            print(f"Помилка бази даних: {e}")
            raise
        finally:
            if conn and not conn.closed:
                conn.close()
                print("Підключення до бази даних закрито")
    if conn is None or conn.closed:
        raise Exception("Не вдалося підключитися до бази даних після декількох спроб")

def insert_users(conn, num_users):
    '''Додає випадкових користувачів до таблиці users'''
    user_ids = []
    with conn.cursor() as cur:
        for _ in range(num_users):
            try:
                fullname = fake.name()
                email = fake.email()
                cur.execute(
                    "INSERT INTO users (fullname, email) VALUES (%s, %s) RETURNING id",
                    (fullname, email)
                )
                user_id = cur.fetchone()[0]
                user_ids.append(user_id)
            except psycopg2.errors.UniqueViolation:
                conn.rollback()
                continue
            except Exception as e:
                print(f"Помилка при вставці користувача: {e}")
                conn.rollback()
        conn.commit()
    print(f"Додано {len(user_ids)} користувачів")
    return user_ids

def insert_tasks(conn, num_tasks, user_ids, status_ids):
    '''Додає випадкові значення до таблиці tasks'''
    if not user_ids:
        print("Помилка: Список user_ids порожній. Спочатку додайте користувачів.")
        return
    
    with conn.cursor() as cur:
        for _ in range(num_tasks):
            try:
                title = fake.sentence(nb_words=6)
                description = fake.text() if random.random() < 0.7 else None
                status_id = random.choice(status_ids)
                user_id = random.choice(user_ids)

                cur.execute(
                    "INSERT INTO tasks (title, description, status_id, user_id) VALUES (%s, %s, %s, %s)",
                    (title, description, status_id, user_id),
                )
            except Exception as e:
                print(f"Помилка при вставці завдання: {e}")
                conn.rollback()
        conn.commit()
    print(f"Додано {num_tasks} завдань")

def get_status_ids(conn):
    '''Отримує всі id статусів із таблиці status'''
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM status")
        rows = cur.fetchall()
        status_ids = [row[0] for row in rows]
    return status_ids

if __name__ == "__main__":
    try:
        with get_connection() as conn:
            status_ids = get_status_ids(conn)
            # Перевіряємо чи статуси вже завантажені
            if not status_ids:
                print("Помилка: Таблиця статусів порожня. Переконайтеся, що create_tables.sql виконався")
            else:
                print(f"Знайдено статуси: {status_ids}")
                user_ids = insert_users(conn, NUMBER_OF_USERS) 
                insert_tasks(conn, NUMBER_OF_TASKS, user_ids, status_ids)
                print("Заповнення бд завершено успішно")

    except Exception as e:
        print(f"Помилка під час заповнення бд: {e}")