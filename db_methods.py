import sqlalchemy
from sqlalchemy import func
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
    words = session.query(Words).order_by(func.random()).limit(4).all()
    return words

def fill_tb():
    if session.query(Words).count() == 0:
        for ru, en in words_dict.items():
            word = Words(ru_word=ru, en_word=en)
            session.add(word)
        session.commit()

def insert_user(telegram_id, user_name):
    user = session.query(Users).filter(Users.telegram_id == telegram_id).first()
    if not user:
        user = Users(telegram_id=telegram_id, username=user_name)
        session.add(user)
        session.commit()

def is_new_user(telegram_id):
    users = session.query(Users).filter(Users.telegram_id == telegram_id).first()
    return False if users else True

def add_word_for_user(telegram_id, word):
    selected_word = word[3]
    user_words = session.query(UserWords).filter(UserWords.telegram_id == telegram_id, UserWords.word_id == selected_word.id).first()
    if user_words:
        return "Данное слово уже добавлено"
    else:
        user_words = UserWords(telegram_id=telegram_id, word_id=selected_word.id)
        session.add(user_words)
        session.commit()
        return "Данное слово добавлено"

def remove_word_for_user(telegram_id, word):
    selected_word = word[3]
    user_words = session.query(UserWords).filter(UserWords.telegram_id == telegram_id, UserWords.word_id == selected_word.id).first()
    if user_words:
        session.delete(user_words)
        session.commit()
    return 'Слово удалено'
