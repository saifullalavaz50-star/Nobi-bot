import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp
import os
TOKEN = "9028360333:AAHUxvQk6rH6MkLJ3CBomp9gSZ6cAMhlGe8"
bot = telebot.TeleBot(TOKEN)
CHANNELS = ["@nobiportal", "@botssnobi"]
LINKS = ["https://t.me/nobiportal", "https://t.me/botssnobi"]
def join_keyboard():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("Channel 1", url=LINKS[0]))
    kb.add(InlineKeyboardButton("Channel 2", url=LINKS[1]))
    kb.add(InlineKeyboardButton("Check Joined", callback_data="check_join"))
    return kb
def is_joined(user_id):
    for ch in CHANNELS:
        try:
            s = bot.get_chat_member(ch, user_id).status
            if s in ["left", "kicked"]:
                return False
        except:
            return False
    return True
@bot.message_handler(commands=['start'])
def start(m):
    name = m.from_user.first_name
    if is_joined(m.from_user.id):
        bot.reply_to(m, "Welcome " + name + " Ab link bhejo")
    else:
        bot.reply_to(m, "Welcome " + name + " Pehle 2 channel join karo", reply_markup=join_keyboard())
@bot.callback_query_handler(func=lambda c: c.data == "check_join")
def check(c):
    if is_joined(c.from_user.id):
        bot.edit_message_text("Sab join ho gaya Ab link bhejo", c.message.chat.id, c.message.message_id)
    else:
        bot.answer_callback_query(c.id, "Abhi join nahi hue")
@bot.message_handler(func=lambda m: "http" in m.text)
def download(m):
    if not is_joined(m.from_user.id):
        bot.reply_to(m, "Pehle channel join karo", reply_markup=join_keyboard())
        return
    url = m.text.strip()
    msg = bot.reply_to(m, "Download ho raha hai...")
    ydl_opts = {}
    ydl_opts['format'] = 'best'
    ydl_opts['outtmpl'] = 'video.%(ext)s'
    ydl_opts['quiet'] = True
    if os.path.exists("cookies.txt"):
        ydl_opts['cookies'] = 'cookies.txt'
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        for f in os.listdir('.'):
            if f.startswith('video.'):
                with open(f, 'rb') as v:
                    bot.send_video(m.chat.id, v, caption="HD Video")
                os.remove(f)
                break
        bot.delete_message(m.chat.id, msg.message_id)
    except Exception as e:
        bot.edit_message_text("Error: " + str(e), m.chat.id, msg.message_id)
print("Bot ON hai")
bot.infinity_polling()
