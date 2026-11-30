import telebot
from telebot import types
import random, time, threading
from datetime import datetime
from flask import Flask
import os

TOKEN = "9161407120:AAECym6OWmCwi20rKDF_FRrcxRu5nxwgHkU"

ADMIN_ID = 0

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

QUESTIONS = [
    ("age",     "Сколько тебе лет?",        ["10-17", "18-25", "26-35", "36-50", "50+"]),
    ("color",   "Любимый цвет?",            ["🔴 Красный","🔵 Синий","🟢 Зелёный","⚫ Чёрный","⚪ Белый","🟣 Фиолетовый","🌈 Все сразу"]),
    ("sport",   "Любимый вид спорта?",      ["⚽ Футбол","🏀 Баскетбол","🏊 Плавание","🏃 Бег","🥊 Бокс","🎮 Киберспорт","🛋 Никакой"]),
    ("clothes", "Любимая одежда?",          ["👕 Худи","👖 Джинсы","👔 Классика","🏋️ Спортивка","👗 Платье","🧥 Всё подряд"]),
    ("pet",     "Любимый питомец?",         ["🐱 Кот","🐶 Собака","🐹 Хомяк","🦜 Попугай","🐠 Рыбки","🐉 Дракон","🚫 Никакой"]),
    ("food",    "Любимая еда?",             ["🍕 Пицца","🥟 Пельмени","🍣 Суши","🍔 Бургер","🥗 Салат","🍫 Шоколад","🍜 Что угодно"]),
    ("season",  "Любимое время года?",      ["🌸 Весна","☀️ Лето","🍂 Осень","❄️ Зима","🌧 Когда дождь"]),
]

sessions = {}
history = []

@bot.message_handler(commands=["start"])
def start(m):
    sessions[m.chat.id] = {"name": None, "answers": {}, "idx": 0}
    bot.send_message(m.chat.id, "🔮 *Матрица Идеальности*\n\nШуточный бот, ничего не взламывает 😄\n\nКак тебя зовут? Напиши имя:", parse_mode="Markdown")

@bot.message_handler(commands=["myid"])
def myid(m):
    bot.reply_to(m, "Твой ID: " + str(m.chat.id))

@bot.message_handler(commands=["top"])
def top_players(m):
    if not history:
        bot.reply_to(m, "Пока никто не играл. Будь первым! 😎")
        return
    sorted_players = sorted(history, key=lambda x: x["score"], reverse=True)
    text = "🏆 *Таблица лидеров (Топ-10)* 🏆\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, player in enumerate(sorted_players[:10]):
        place = medals[i] if i < 3 else f"{i+1}."
        text += f"{place} {player['name']} — {player['score']}%\n"
    bot.send_message(m.chat.id, text, parse_mode="Markdown")

@bot.message_handler(func=lambda m: sessions.get(m.chat.id) and sessions[m.chat.id]["name"] is None)
def get_name(m):
    name = (m.text or "").strip()[:30] or "Безымянный"
    s = sessions[m.chat.id]
    s["name"] = name
    bot.send_message(m.chat.id, "Приятно познакомиться, *" + name + "*! 😎", parse_mode="Markdown")
    ask_q(m.chat.id, s)

def ask_q(chat_id, s):
    idx = s["idx"]
    if idx >= len(QUESTIONS):
        threading.Thread(target=analyze, args=(chat_id, s), daemon=True).start()
        return
    key, text, opts = QUESTIONS[idx]
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(*[types.InlineKeyboardButton(o, callback_data="q:" + str(idx) + ":" + str(i)) for i, o in enumerate(opts)])
    bot.send_message(chat_id, "*" + str(idx+1) + "/" + str(len(QUESTIONS)) + ".* " + text, parse_mode="Markdown", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("q:"))
def on_answer(c):
    chat_id = c.message.chat.id
    s = sessions.get(chat_id)
    if not s or s["name"] is None:
        bot.answer_callback_query(c.id, "Начни с /start", show_alert=True); return
    parts = c.data.split(":")
    idx, opt = int(parts[1]), int(parts[2])
    if idx != s["idx"]:
        bot.answer_callback_query(c.id, "Устарело 🙂", show_alert=True); return
    key, _, opts = QUESTIONS[idx]
    s["answers"][key] = opts[opt]
    s["idx"] += 1
    try: bot.edit_message_reply_markup(chat_id, c.message.message_id, reply_markup=None)
    except: pass
    bot.answer_callback_query(c.id)
    ask_q(chat_id, s)

def analyze(chat_id, s):
    name, ans = s["name"], s["answers"]
    msg = bot.send_message(chat_id, "🔍 *Запускаю анализ...*\n\n0% [░░░░░░░░░░]", parse_mode="Markdown")
    checks = [
        ("Анализирую имя «" + name + "»...", True),
        ("Возраст " + ans.get("age","?") + ": сканирую энергию", True),
        ("Цвет " + ans.get("color","?") + ": совместимость с аурой", random.random() < 0.8),
        ("Спорт " + ans.get("sport","?") + ": тест физухи", random.random() < 0.7),
        ("Одежда " + ans.get("clothes","?") + ": оценка стиля", random.random() < 0.8),
        ("Питомец " + ans.get("pet","?") + ": уровень милоты", True),
        ("Еда " + ans.get("food","?") + ": проверка вкуса", True),
        ("Время года " + ans.get("season","?") + ": синхронизация", random.random() < 0.8),
        ("Проверяю чувство юмора", random.random() < 0.8),
        ("Финальная сверка с базой идеальных", True),
    ]
    yes = 0
    for i, (line, ok) in enumerate(checks, 1):
        time.sleep(1.2)
        pct = i * 10
        if ok: yes += 1
        filled = "█" * i
        empty = "░" * (10 - i)
        bar = f"[{filled}{empty}]"
        mark = "✅" if ok else "❌"
        text = f"*{pct}%* {bar}\n\n{line}\n{mark}"
        try:
            bot.edit_message_text(chat_id=chat_id, message_id=msg.message_id, text=text, parse_mode="Markdown")
        except: pass

    score = int(round(yes / len(checks) * 100))
    if score == 100:   title = "🏆 ИДЕАЛЬНЫЙ ЧЕЛОВЕК — 100%"
    elif score >= 90:  title = "✨ Идеален на " + str(score) + "%"
    elif score >= 80:  title = "😎 Очень хорош — " + str(score) + "%"
    elif score >= 70:  title = "🙂 Норм — " + str(score) + "%"
    else:              title = "😅 Своеобразный — " + str(score) + "%"

    kb = types.InlineKeyboardMarkup()
    share_text = f"Моя оценка идеальности: {title}! А какая у тебя? 👇"
    kb.add(types.InlineKeyboardButton("📢 Поделиться результатом", switch_inline_query=share_text))

    try:
        bot.edit_message_text(
            chat_id=chat_id, message_id=msg.message_id, 
            text=f"🎉 *Анализ завершён!*\n\nИгрок: *{name}*\nОценка: *{title}*\n\nСпасибо за игру! Нажми /start заново или /top для таблицы лидеров.", 
            parse_mode="Markdown", reply_markup=kb
        )
    except: pass

    rec = {"chat_id": chat_id, "name": name, "answers": dict(ans), "score": score, "title": title, "time": datetime.now().strftime("%Y-%m-%d %H:%M")}
    history.append(rec)

@bot.message_handler(func=lambda m: True)
def fallback(m):
    bot.send_message(m.chat.id, "Жми кнопки 👆 или /start заново. /top - лидеры.")

@app.route('/')
def home():
    return "Bot is running!"

def run_bot():
    print("Бот запущен...")
    bot.infinity_polling(timeout=10, long_polling_timeout=5)

if __name__ == '__main__':
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
