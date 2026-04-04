import random
import telebot
from requests import RequestException
from telebot import types
from telebot.apihelper import ApiTelegramException

from db_methods import random_4words, insert_user, add_word_for_user, remove_word_for_user, is_new_user, fill_tb

token = ''
bot=telebot.TeleBot(token)
user_word = {}
status = {}


def safe_send_message(chat_id, text, reply_markup=None):
    try:
        bot.send_message(chat_id, text, reply_markup=reply_markup)
        return True

    except ApiTelegramException as e:
        print(f"[ApiTelegramException] send_message: {e}")
        return False

    except RequestException as e:
        print(f"[RequestException] send_message: {e}")
        return False


@bot.message_handler(commands=['start'])
def start_message(message):
    status = is_new_user(message.from_user.id)

    if status is None:
        safe_send_message(message.chat.id, "Ошибка подключения к базе данных")
        return

    if status:
        inserted = insert_user(message.from_user.id, message.from_user.username)

        if not inserted:
            safe_send_message(message.chat.id, "Ошибка при регистрации пользователя")
            return

        safe_send_message(message.chat.id, "Привет ✌️ Начнем обучение")
    else:
        safe_send_message(message.chat.id, "С возвращением, продолжим обучение")

    output_word(message)


def output_word(message):
    words = random_4words()

    if not words or len(words) < 4:
        safe_send_message(
            message.chat.id,
            "Ошибка: не удалось получить 4 слова из базы данных"
        )
        return None

    user_word[message.from_user.id] = words

    safe_send_message(message.chat.id,f"Какой правильный перевод слова:\n{words[3].ru_word}")
    output_cards(message, words)
    return words


def output_cards(message, words):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

    btn_add_word = types.KeyboardButton("Добавить слово")
    btn_del_word = types.KeyboardButton("Удалить слово")
    btn_next = types.KeyboardButton("Продолжить")

    btns_card = [types.KeyboardButton(word.en_word) for word in words]
    random.shuffle(btns_card)

    btns_card.extend([btn_add_word, btn_del_word, btn_next])
    markup.add(*btns_card)

    safe_send_message(message.chat.id, 'Выберите правильный ответ', reply_markup=markup)


def get_current_words(message):
    words = user_word.get(message.from_user.id)

    if not words or len(words) < 4:
        return None

    return words


@bot.message_handler(func=lambda message: message.text == 'Добавить слово')
def add_word(message):
    words = get_current_words(message)

    if not words:
        safe_send_message(message.chat.id, "Сначала нажмите /start")
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_yes = types.KeyboardButton("Да")
    btn_no = types.KeyboardButton("Нет")

    markup.add(btn_yes, btn_no)
    safe_send_message(message.chat.id,
                      f"Вы действительно хотите добавить слово '{words[3].ru_word}-{words[3].en_word}' для дальнейшего повторения?",
                      reply_markup=markup)
    status[message.from_user.id] = "add"


@bot.message_handler(func=lambda message: message.text in ["Да", "Нет"])
def send_yes_or_no(message):
    words = get_current_words(message)

    if not words:
        safe_send_message(message.chat.id, "Сначала нажмите /start")
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

    btn_add_word = types.KeyboardButton("Добавить слово")
    btn_del_word = types.KeyboardButton("Удалить слово")
    btn_next = types.KeyboardButton("Продолжить")

    markup.add(btn_add_word, btn_del_word, btn_next)

    if status[message.from_user.id] == 'add':
        data = add_word_for_user(message.from_user.id, words[3])
        if message.text == "Да":
            safe_send_message(message.chat.id, data + "\nЧто делаем дальше?", reply_markup=markup)
        elif message.text == "Нет":
            safe_send_message(message.chat.id, "Что делаем дальше?", reply_markup=markup)
    elif status[message.from_user.id] == 'del':
        data = remove_word_for_user(message.from_user.id, words[3])
        if message.text == "Да":
            safe_send_message(message.chat.id, data + "\nЧто делаем дальше?", reply_markup=markup)
        elif message.text == "Нет":
            safe_send_message(message.chat.id, "Что делаем дальше?", reply_markup=markup)


@bot.message_handler(func=lambda message: message.text == 'Удалить слово')
def remove_word(message):
    words = get_current_words(message)

    if not words:
        safe_send_message(message.chat.id, "Сначала нажмите /start")
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_yes = types.KeyboardButton("Да")
    btn_no = types.KeyboardButton("Нет")

    markup.add(btn_yes, btn_no)
    safe_send_message(message.chat.id,
                      f"Вы действительно хотите удалить слово '{words[3].ru_word}-{words[3].en_word}'?",
                      reply_markup=markup)
    status[message.from_user.id] = "del"


@bot.message_handler(func=lambda message: message.text == 'Продолжить')
def next_cards(message):
    words = get_current_words(message)

    if not words:
        safe_send_message(message.chat.id, "Сначала нажмите /start")
        return

    output_word(message)


def included_in_list(message):
    words = user_word.get(message.from_user.id)

    if not words or len(words) < 4:
        return False

    words_user = [x.en_word for x in words]
    return message.text in words_user


@bot.message_handler(func=included_in_list)
def echo_all(message):
    words = get_current_words(message)

    if not words:
        safe_send_message(message.chat.id, "Сначала нажмите /start")
        return

    selected_word = words[3].en_word

    if message.text == selected_word:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        btn_add_word = types.KeyboardButton("Добавить слово")
        btn_del_word = types.KeyboardButton("Удалить слово")
        btn_next = types.KeyboardButton("Продолжить")
        markup.add(btn_add_word, btn_del_word, btn_next)
        safe_send_message(message.chat.id, 'Это правильный ответ', reply_markup=markup)
    else:
        safe_send_message(message.chat.id, 'Это не правильный ответ. Попробуйте еще раз')


@bot.message_handler(func=lambda message: True)
def fallback_message(message):
    safe_send_message(message.chat.id,"Пожалуйста, используйте кнопки или нажмите /start")


if __name__ == '__main__':
    if not fill_tb():
        print("Не удалось заполнить таблицу Words")

    try:
        bot.infinity_polling(skip_pending=True)

    except ApiTelegramException as e:
        print(f"[ApiTelegramException] polling: {e}")

    except RequestException as e:
        print(f"[RequestException] polling: {e}")

    except Exception as e:
        print(f"[UnexpectedError] polling: {e}")