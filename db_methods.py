import sqlalchemy
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError
from sqlalchemy.orm import sessionmaker
from models import create_tables, Words, Users, UserWords

DB_USER = "postgres"
DB_PASSWORD = ""
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = ""

DSN = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = sqlalchemy.create_engine(DSN)
create_tables(engine)

Session = sessionmaker(bind=engine)
session = Session()

words_dict = {
    "книга": "book",
    "стол": "table",
    "окно": "window",
    "дом": "house",
    "машина": "car",
    "город": "city",
    "река": "river",
    "солнце": "sun",
    "луна": "moon",
    "звезда": "star",
    "дерево": "tree",
    "цветок": "flower",
    "собака": "dog",
    "кошка": "cat",
    "школа": "school",
    "учитель": "teacher",
    "студент": "student",
    "яблоко": "apple",
    "хлеб": "bread",
    "вода": "water"
}


def random_4words():
    try:
        words = session.query(Words).order_by(func.random()).limit(4).all()

        if len(words) < 4:
            print("[WARNING] random_4words: в базе меньше 4 слов")
            return None

        return words

    except OperationalError as e:
        session.rollback()
        print(f"[OperationalError] random_4words: {e}")
        return  None

    except SQLAlchemyError as e:
        session.rollback()
        print(f"[SQLAlchemyError] random_4words: {e}")
        return None


def fill_tb():
    try:
        is_emtpy = session.query(Words).first()
        if not is_emtpy:
            for ru, en in words_dict.items():
                word = Words(ru_word=ru, en_word=en)
                session.add(word)
            session.commit()

        return True

    except OperationalError as e:
        session.rollback()
        print(f"[OperationalError] fill_tb: {e}")
        return  False

    except SQLAlchemyError as e:
        session.rollback()
        print(f"[SQLAlchemyError] fill_tb: {e}")
        return False


def insert_user(telegram_id, user_name):
    try:
        user = session.query(Users).filter(Users.telegram_id == telegram_id).first()

        if not user:
            user = Users(telegram_id=telegram_id, username=user_name)
            session.add(user)
            session.commit()

        return True

    except IntegrityError as e:
        session.rollback()
        print(f"[IntegrityError] insert_user: {e}")
        return False

    except OperationalError as e:
        session.rollback()
        print(f"[OperationalError] insert_user: {e}")
        return False

    except SQLAlchemyError as e:
        session.rollback()
        print(f"[SQLAlchemyError] insert_user: {e}")
        return False


def is_new_user(telegram_id):
    try:
        users = session.query(Users).filter(Users.telegram_id == telegram_id).first()
        return users is None

    except OperationalError as e:
        session.rollback()
        print(f"[OperationalError] is_new_user: {e}")
        return None

    except SQLAlchemyError as e:
        session.rollback()
        print(f"[SQLAlchemyError] is_new_user: {e}")
        return None


def add_word_for_user(telegram_id, word):
    if word is None:
        return "Ошибка: слово не выбрано"

    try:
        user_word = (session.query(UserWords).
                      filter(UserWords.telegram_id == telegram_id, UserWords.word_id == word.id).first())

        if user_word:
            return f"Слово '{word.ru_word}-{word.en_word}' уже добавлено"
        else:
            user_words = UserWords(telegram_id=telegram_id, word_id=word.id)
            session.add(user_words)
            session.commit()
            return f"Слово '{word.ru_word}-{word.en_word}' добавлено"

    except OperationalError as e:
        session.rollback()
        print(f"[OperationalError] add_word_for_user: {e}")
        return "Ошибка подключения к базе данных"

    except SQLAlchemyError as e:
        session.rollback()
        print(f"[SQLAlchemyError] add_word_for_user: {e}")
        return "Ошибка базы данных"


def remove_word_for_user(telegram_id, word):
    if word is None:
        return "Ошибка: слово не выбрано"

    try:
        user_word = (session.query(UserWords).
                      filter(UserWords.telegram_id == telegram_id, UserWords.word_id == word.id).first())

        if not user_word:
            return f"Слово '{word.ru_word}-{word.en_word}' не найдено в списке"

        session.delete(user_word)
        session.commit()
        return f"Слово '{word.ru_word}-{word.en_word}'удалено"

    except OperationalError as e:
        session.rollback()
        print(f"[OperationalError] remove_word_for_user: {e}")
        return "Ошибка подключения к базе данных"

    except SQLAlchemyError as e:
        session.rollback()
        print(f"[SQLAlchemyError] remove_word_for_user: {e}")
        return "Ошибка базы данных"