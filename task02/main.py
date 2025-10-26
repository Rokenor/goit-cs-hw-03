import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

# Налаштування підключення до MongoDB
try:
    # Підключення до локального сервера MongoDB
    client = MongoClient('mongodb://localhost:27017/')

    # Перевірка підключення
    client.admin.command('ping')
    print("Підключення до MongoDB успішне.")

    # Вибір бази даних та колекції
    db = client['cats_db']
    collection = db['cats']

except ConnectionFailure:
    print("Не вдалося підключитися до MongoDB. Переконайтеся, що Docker-контейнер запущено.")
    sys.exit(1)

# CRUD операції
def create_cat(name: str, age: int, features: list):
    '''Створює та додає кота до колекції'''
    try:
        cat = {
            "name": name,
            "age": age,
            "features": features
        }
        result = collection.insert_one(cat)
        print(f"Кота '{name}' додано з ID: {result.inserted_id}")
    except OperationFailure as e:
        print(f"Помилка при додаванні кота: {e.details}")
    except Exception as e:
        print(f"Сталася помилка: {e}")

def read_all_cats():
    '''Виводить усіх котів з колекції'''
    try:
        cats = list(collection.find())
        if not cats:
            print("Колекція котів порожня.")
            return
        
        print("Список котів у колекції:")
        for cat in cats:
            print(cat)
        print(f"Всього котів: {len(cats)}")
        print("---------------------------------")

    except Exception as e:
        print(f"Сталася помилка при читанні котів: {e}")

def read_cat_by_name(name: str):
    '''Виводить інформацію про кота за ім'ям'''
    try:
        cat = collection.find_one({"name": name})
        if cat:
            print(f"Інформація про кота '{name}'")
            print(cat)
            print("---------------------------------")
        else:
            print(f"Кіт з ім'ям '{name}' не знайдений.")
    except Exception as e:
        print(f"Сталася помилка при пошуку кота: {e}")

def update_cat_age(name: str, new_age: int):
    '''Оновлює вік кота за ім'ям'''
    try:
        result = collection.update_one(
            {"name": name},
            {"$set": {"age": new_age}}
        )

        if result.matched_count > 0:
            if result.modified_count > 0:
                print(f"Вік кота '{name}' оновлено до {new_age}.")
            else:
                print(f"Кіт '{name}' вже має вік {new_age}.")
        else:
            print(f"Кіт з ім'ям '{name}' не знайдений.")
    except Exception as e:
        print(f"Сталася помилка при оновленні віку кота: {e}")

def add_cat_feature(name: str, new_feature: str):
    '''Додає нову характеристику коту за ім'ям'''
    try:
        result = collection.update_one(
            {"name": name},
            {"$addToSet": {"features": new_feature}}
        )

        if result.matched_count > 0:
            if result.modified_count > 0:
                print(f"Характеристика '{new_feature}' додана коту '{name}'.")
            else:
                print(f"Кіт '{name}' вже має характеристику '{new_feature}'.")
        else:
            print(f"Кіт з ім'ям '{name}' не знайдений.")
    except Exception as e:
        print(f"Сталася помилка при додаванні характеристики коту: {e}")

def delete_cat_by_name(name: str):
    '''Видаляє кота за ім'ям'''
    try:
        result = collection.delete_one({"name": name})

        if result.deleted_count > 0:
            print(f"Кіт '{name}' видалений з колекції.")
        else:
            print(f"Кіт з ім'ям '{name}' не знайдений.")
    except Exception as e:
        print(f"Сталася помилка при видаленні кота: {e}")

def delete_all_cats():
    '''Видаляє усіх котів з колекції'''
    try:
        result = collection.delete_many({})
        print(f"Видалено {result.deleted_count} котів з колекції.")
    except Exception as e:
        print(f"Сталася помилка при видаленні котів: {e}")

if __name__ == "__main__":
    # Демонстрація CRUD операцій
    try:
        # Очистимо колекцію перед початком
        print("\nОчищення колекції котів...")
        delete_all_cats()

        # Створення котів
        print("\nДодавання котів...")
        create_cat("Барсик", 3, ["ходить в капці", "дає себе гладити", "рудий"])
        create_cat("Мурка", 2, ["грає з клубком", "любить рибу", "сіра"])
        create_cat("Васька", 5, ["спить цілий день", "любить м'ясо", "чорний"])

        # Читання усіх котів
        print("\nЧитання усіх котів...")
        read_all_cats()

        print("\nЧитання кота за ім'ям 'Мурка'...")
        read_cat_by_name("Мурка")

        print("\nЧитання кота якого немає 'Пушок'...")
        read_cat_by_name("Пушок")

        # Оновлення котів
        print("\nОновлення віку кота 'Барсик'...")
        update_cat_age("Барсик", 4)
        read_cat_by_name("Барсик")

        print("\nДодавання характеристики коту 'Мурка'...")
        add_cat_feature("Мурка", "любить спати на підвіконні")
        read_cat_by_name("Мурка")

        print('\nСпроба додати існуючу характеристику коту "Мурка"...')
        add_cat_feature("Мурка", "любить рибу")
        read_cat_by_name("Мурка")

        # Видалення котів
        print("\nВидалення кота 'Васька'...")
        delete_cat_by_name("Васька")
        read_all_cats()

        print("\nВидалення усіх котів...")
        delete_all_cats()
        read_all_cats()

    except Exception as e:
        print(f"Сталася помилка: {e}")
    finally:
        # Закриття підключення до MongoDB
        client.close()
        print("Підключення до MongoDB закрито.")