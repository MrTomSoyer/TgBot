import random
import telebot
from telebot import types
from db_methods import random_4words, insert_user, add_word_for_user, remove_word_for_user, is_new_user, fill_tb

token = ''

bot=telebot.TeleBot(token)
fill_tb()
target_word = random_4words()


@bot.message_handler(commands=['start'])
def start_message(message):
    if  is_new_user(message.from_user.id):
        insert_user(message.from_user.id, message.from_user.username)
        bot.send_message(message.chat.id,"Привет ✌️. Начнем обучение ")
    else:
        bot.send_message(message.chat.id, "С возвращением, продолжим обучение ")
    output_word(message)

def output_word(message):
    words = random_4words()

    global target_word
    target_word = words

    bot.send_message(message.chat.id, f"Какой правильный перевод слова:\n {words[3].ru_word}")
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
    bot.send_message(message.chat.id, 'Выберите правильный ответ', reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == 'Добавить слово')
def add_word(message):
    data = add_word_for_user(message.from_user.id, target_word)
    bot.send_message(message.chat.id, data)

@bot.message_handler(func=lambda message: message.text == 'Удалить слово')
def remove_word(message):
    data = remove_word_for_user(message.from_user.id, target_word)
    bot.send_message(message.chat.id, data)

@bot.message_handler(func=lambda message: message.text == 'Продолжить')
def next_cards(message):
    output_word(message)

@bot.message_handler(func=lambda m: True)
def echo_all(message):
    selected_word = target_word[3]
    if message.text == selected_word.en_word:
        bot.send_message(message.chat.id, 'Это правильный ответ')
    else:
        bot.send_message(message.chat.id, 'Это не правильный ответ. Попробуйте еще раз')

if __name__ == '__main__':
    bot.infinity_polling(skip_pending=True)