import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
import requests
from flask import Flask
import threading
import os

BOT_TOKEN = "9215801403:AAFIlmBwBp9YWSs8ZNWzxrkCGVZsmEUj_3E"
ADMIN_ID = 7780415957

user_gh = "nevot1x1999"
repo_gh = "Global-Core"
GAME_URL = "https://" + user_gh + ".github.io/" + repo_gh + "/"

db_name = "global-core-29d3d-default-rtdb"
FIREBASE_DB_URL = "https://" + db_name + ".firebaseio.com"

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

@app.route('/')
def home():
    return "Global Core Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

def save_user(user_id, username):
    try:
        url = f"{FIREBASE_DB_URL}/bot_users/{user_id}.json"
        requests.put(url, json={"username": username or "Player"})
    except Exception as e:
        print("Error saving to DB:", e)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    save_user(user_id, message.from_user.first_name)

    markup = InlineKeyboardMarkup()
    btn_play = InlineKeyboardButton(
        text="⚡ ИГРАТЬ / PLAY GLOBAL CORE",
        web_app=WebAppInfo(url=GAME_URL)
    )
    markup.add(btn_play)

    text = (
        "⚡ <b>GLOBAL CORE — Online Neon Raid!</b>\n\n"
        "🇷🇺 Ломай общее мировое Ядро в реальном времени, прокачивай дронов, "
        "попадай в Топ-10 и участвуй в живых админ-ивентах!\n\n"
        "🇺🇸 Break the shared world Core in real time, upgrade orbital drones, "
        "climb the Top-10 leaderboard, and join live admin events!"
    )
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

@bot.message_handler(commands=['send'])
def broadcast_message(message):
    if message.from_user.id != ADMIN_ID:
        return
    text_to_send = message.text.replace('/send', '').strip()
    if not text_to_send:
        bot.reply_to(message, "Напиши текст после команды: `/send Текст`", parse_mode="Markdown")
        return
    try:
        resp = requests.get(f"{FIREBASE_DB_URL}/bot_users.json").json()
        if not resp:
            bot.reply_to(message, "База игроков пока пуста.")
            return
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("⚡ Ворваться в рейд!", web_app=WebAppInfo(url=GAME_URL)))
        count = 0
        for uid in resp.keys():
            try:
                bot.send_message(int(uid), text_to_send, parse_mode="HTML", reply_markup=markup)
                count += 1
            except Exception:
                pass
        bot.reply_to(message, f"✅ Доставлено игрокам: {count}")
    except Exception as e:
        bot.reply_to(message, f"Ошибка: {e}")

@bot.message_handler(func=lambda m: True)
def handle_messages(message):
    if message.from_user.id == ADMIN_ID and message.reply_to_message:
        try:
            target_id = int(message.reply_to_message.text.split("ID: ")[1].split(" ")[0])
            bot.send_message(target_id, f"💬 <b>Ответ разработчика:</b>\n{message.text}", parse_mode="HTML")
            bot.reply_to(message, "✅ Ответ отправлен!")
        except Exception:
            pass
    elif message.from_user.id != ADMIN_ID:
        forward_text = f"📩 Сообщение от игрока (ID: {message.from_user.id} | @{message.from_user.username}):\n\n{message.text}"
        bot.send_message(ADMIN_ID, forward_text)
        bot.reply_to(message, "Твое сообщение передано разработчику! ⚡")

if __name__ == "__main__":
    threading.Thread(target=run_web).start()
    print("Bot started...")
    bot.infinity_polling()
