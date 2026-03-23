#импорт нужных библиотек
import telebot
import sqlite3
import random
import io
from datetime import datetime, timedelta
from telebot import types
#создание базы данных
connect = sqlite3.connect('mytelebotdata.db', check_same_thread=False)
cur = connect.cursor()
#токен бота
token='8300170377:AAHC-1CRry3UyZv0KuqjVpT8GXknyM9wbA0'
bot=telebot.TeleBot(token)

reg_list = []
#статистика пользователя
def log_user_search(message, word):
    user = message.from_user
    user_id = user.id
    cur.execute('''INSERT INTO Statistics (user_id, word) VALUES (?, ?) ''', (user_id, word))
    update_user_summary(user_id)
    connect.commit()
def update_user_summary(user_id):
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    update_period_summary(user_id, 'day', today, today)
    update_period_summary(user_id, 'week', week_ago, today)
    update_period_summary(user_id, 'month', month_ago, today)

def update_period_summary(user_id, period_type, start_date, end_date):
    
    cur.execute('''
    SELECT COUNT(*) FROM Statistics WHERE user_id = ? AND date(search_date) BETWEEN ? AND ? ''', (user_id, start_date, end_date))
    
    count = cur.fetchone()[0]
    
    cur.execute('''INSERT OR REPLACE INTO StatsSummary (user_id, period_type, period_start, period_end, search_count, last_updated)
    VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)''', (user_id, period_type, start_date, end_date, count))
    
    connect.commit()

#команда /start и меню бота
@bot.message_handler(commands=['start'])
def start_message(message):
    chat_id = message.chat.id
    keyboard = telebot.types.InlineKeyboardMarkup()
    button_trans = telebot.types.InlineKeyboardButton(text="🇬🇧Перевод🇷🇺",
                                                     callback_data='translate')
    button_word = telebot.types.InlineKeyboardButton(text="‼️Слово дня‼️",
                                                       callback_data='verbday')
    button_status = telebot.types.InlineKeyboardButton(text="📄Статистика📄",
                                                       callback_data='change_data')
    button_zametki = telebot.types.InlineKeyboardButton(text="📝Заметки📝",
                                                       callback_data='zametki')
    button_help = telebot.types.InlineKeyboardButton(text="Написать в поддержку",
                                                        callback_data='help')
    keyboard.add(button_help)
    keyboard.add(button_trans)
    keyboard.add(button_word)
    keyboard.add(button_status)
    keyboard.add(button_zametki)
    # keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    # button_support = telebot.types.KeyboardButton(text="Перевод с Русского на Английский")
    # keyboard.add(button_support)
    bot.send_message(chat_id, '''Привет👋. Я переводчик слов.
Выберите нужную тебе опцию''', reply_markup=keyboard)
@bot.callback_query_handler(func=lambda call: call.data == 'help')
#функкция - "тех-поддержка бота"
def helpa_message(call):
    message = call.message
    chat_id4 = message.chat.id
    bot.send_message(chat_id4,'''По поводу проблем с ботом писать
- @AKuleshov2010''')
#функция - "Перевод"
@bot.callback_query_handler(func=lambda call: call.data == 'translate')
def save_btn(call):
    message = call.message
    chat_id = message.chat.id
    bot.send_message(chat_id, "Введите  слово")
    bot.register_next_step_handler(message, find_word)
def find_word(message):
    word = message.text
    print(message.text)
    log_user_search(message, word)
    cur.execute(f"SELECT * FROM Vocabulary WHERE ENGLISH = ?", (word, ))
    result = cur.fetchall()
    if result:
        image_file = io.BytesIO(result[0][5])
        try:
            bot.send_photo(message.chat.id, photo=image_file)
        except:
            pass
        answer = f'''
        {result[0][2]}
    Перевод: {result[0][1]}
    Транскрипция: {result[0][3]}
    {result[0][4]}
        '''
        bot.send_message(message.chat.id, answer)
    else:
        bot.send_message(message.chat.id, "К сожалению в словаре нет такого слова")
@bot.callback_query_handler(func=lambda call: call.data == 'verbday')
def random_word(call):
    cur.execute("SELECT COUNT(*) FROM Vocabulary")
    count = cur.fetchall()[0][0]
    random_id = random.randint(1, count)

    cur.execute("SELECT * FROM Vocabulary WHERE ID = ?", (random_id,))
    result = cur.fetchall()
    image_file = io.BytesIO(result[0][5])
    try:
        bot.send_photo(call.message.chat.id, photo=image_file)
    except:
        pass
    answer = f'''
    {result[0][2]}
Перевод: {result[0][1]}
Транскрипция: {result[0][3]}
{result[0][4]}
    '''
    bot.send_message(call.message.chat.id, answer)
@bot.callback_query_handler(func=lambda call: call.data == 'change_data')
def stat(call):
    message = call.message
    user_id = message.from_user.id
    print(message)
    #cur.execute('''
    #SELECT 
        #(SELECT COUNT(*) FROM Statistics WHERE user_id = ?) as total,
        #(SELECT COUNT(*) FROM Statistics WHERE user_id = ? AND date(search_date) = date('now')) as today,
        #(SELECT search_count FROM StatsSummary WHERE user_id = ? AND period_type = 'week') as week,
        #(SELECT search_count FROM StatsSummary WHERE user_id = ? AND period_type = 'month') as month
    #''', (user_id, user_id, user_id, user_id))
    cur.execute('''
        SELECT COUNT(*) FROM Statistics WHERE user_id = ?
    ''', (user_id, ))    
    
    stats = cur.fetchone()
    print(stats)
    total_searches = stats[0] or 0
    #today_searches = stats[1] or 0
    #week_searches = stats[2] or 0
    #month_searches = stats[3] or 0

    cur.execute('''
    SELECT word, search_date FROM Statistics 
    WHERE user_id = ? 
    ORDER BY search_date DESC LIMIT 5
    ''', (user_id,))
    
    recent_searches = cur.fetchall()

    stats_text = ""
    stats_text += f"Всего поисков: {total_searches}\n"
    #stats_text += f"За сегодня: {today_searches}\n"
    #stats_text += f"За неделю: {week_searches}\n"
    #stats_text += f"За месяц: {month_searches}\n\n"
    
    if recent_searches:
        stats_text += "Последние запросы:\n"
        for word, date in recent_searches:
            stats_text += f"• {word} ({date[:10]})\n"
    
    bot.send_message(message.chat.id, stats_text)
    

#def register_message(call):
    #message = call.message
    #chat_id = message.chat.id
    #keyboard = telebot.types.InlineKeyboardMarkup()
    #reg = telebot.types.InlineKeyboardButton(text="Зарегистрировать аккаунт",
                                            #callback_data='registration')
    #noreg = telebot.types.InlineKeyboardButton(text="Не хочу",
                                            #callback_data='noregistration')
    #stat = telebot.types.InlineKeyboardButton(text="Статистика",
                                               #callback_data='stat')
    #keyboard.add(stat)
    #keyboard.add(noreg)
    #keyboard.add(reg)
    #bot.send_message(chat_id, '''Прежде чем пользоваться опцией
#- 📄Статистика📄
#Вам нужно зарегистрировать аккаунт
#Чтобы это сделать нужно нажать кнопку - Зарегистрировать аккаунт''', reply_markup=keyboard)
#@bot.callback_query_handler(func=lambda call: call.data == 'noregistration')
#def noreg(call):
    #message = call.message
    #chat_id3 = message.chat.id
    #bot.send_message(chat_id3,'Жаль😞.')
    
    
    
#@bot.callback_query_handler(func=lambda call: call.data == 'stat')
#def stat(call):
    #message = call.message
    #chat_id3 = message.chat.id
    #try:
        #cur.execute("SELECT * FROM Account WHERE chat_id = ?", (chat_id3,))
        #result = cur.fetchall()
        #if result:
            #bot.send_message(chat_id3, f'''Статистика
            #Ник - {reg_list[0]}
            #Пароль - {reg_list[1]}
            #Status - {reg_list[2]}''')
    #except:
        #bot.send_message(chat_id3,'Чтобы увидеть статистику нужна зарегаться')
#@bot.callback_query_handler(func=lambda call: call.data == 'registration')
#def registr(call):
    #message = call.message
    #chat_id1 = message.chat.id
    #bot.send_message(chat_id1,'Теперь вам нужно ввести ник и пароль')
    #bot.register_next_step_handler(message, nick)
#def nick(message):
    #start_status = "Новичек"
    #nick = message.text
    #alf = 'qwertyuiopasdfghjklzxcvbnm'
    #num = '1234567890'
    #inicial = '!@#$%&^*()_+=-?:;№"'
    #Check1 = False
    #Check2 = False
    #Check3 = False
    #if len(nick)>= 8:
        #Check1 = True
    #for i in nick:
        #if i in alf:
            #Check2 = True
    #for i in nick:
        #if i in num:
            #Check3 = True
    #if Check1 and Check2 and Check3:
        #reg_list.append(nick)
        #bot.send_message(message.chat.id,"Отлично.Теперь введите пароль")
        #bot.register_next_step_handler(message, password)
    #else:
        #bot.send_message(message.chat.id,"Ошибка: Измените никнейм")
#def password(message):
    #status = "Новичок"
    #password = message.text
    #alf = 'qwertyuiopasdfghjklzxcvbnm'
    #num = '1234567890'
    #inicial = '!@#$%&^*()_+=-?:;№"'
    #Check1 = False
    #Check2 = False
    #Check3 = False
    #Check4 = False
    #if len(password)>= 8:
        #Check1 = True
    #for i in password:
        #if i in alf:
            #Check2 = True
    #for i in password:
        #if i in num:
            #Check3 = True
    #for i in password:
        #if i in inicial:
            #Check4 = True
    #if Check1 and Check2 and Check3 and Check4:
        #bot.send_message(message.chat.id,"Молодец. Теперь чтобы пользоваться опцией. ")
        #reg_list.append(password)
        #reg_list.append(status)
        #cur.execute('''INSERT INTO Account(nick, password, status) VALUES(?,?,?)''', (reg_list[0], reg_list[1], reg_list[2],) )
    #else:
        #bot.send_message(message.chat.id,"Ошибка: Измените пароль")
# @bot.message_handler(func=lambda message: message.text == 'Перевод с Русского на Английский')
# def message_reply(message):
#     bot.send_message(message.chat.id,'Введите слово')
# def message_accept(message):
#         cur.execute(f"SELECT Russian, ENGLISH FROM Vocabulary WHERE ENGLISH = (?)", (message ,))
#         result = cur.fetchall
#         bot.send_message(message.chat.id,result)
bot.infinity_polling()