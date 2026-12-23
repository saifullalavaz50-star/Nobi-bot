import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8691767522:AAFfufEvk9kgg28gGcPxSeFEf11hCjfjt28"
bot = telebot.TeleBot(TOKEN)

waiting = []
pairs = {}
users = {}

COUNTRIES = ["India","Pakistan","Bangladesh","Nepal","USA","UK","UAE","Saudi Arabia","Canada","Australia","Other"]

def age_kb():
    kb = InlineKeyboardMarkup(row_width=4)
    for a in ["13","14","15","16","17","18","19","20","21","22","23","24","25+"]:
        kb.add(InlineKeyboardButton(a, callback_data="AGE_" + a))
    return kb

def gender_kb():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("Male", callback_data="GENDER_Male"))
    kb.add(InlineKeyboardButton("Female", callback_data="GENDER_Female"))
    kb.add(InlineKeyboardButton("Other", callback_data="GENDER_Other"))
    return kb

def country_kb():
    kb = InlineKeyboardMarkup(row_width=2)
    for c in COUNTRIES:
        kb.add(InlineKeyboardButton(c, callback_data="COUNTRY_" + c))
    return kb

def action_kb():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("🔍 Search Stranger", callback_data="SEARCH"))
    kb.add(InlineKeyboardButton("⏭ Next", callback_data="NEXT"), InlineKeyboardButton("⛔ Stop", callback_data="STOP"))
    return kb

def do_search(uid):
    if uid in pairs:
        bot.send_message(uid, "Tu already chat me hai.")
        return
    if uid in waiting:
        bot.send_message(uid, "Already searching...")
        return
    if len(waiting) == 0:
        waiting.append(uid)
        bot.send_message(uid, "Searching... wait kar", reply_markup=action_kb())
        return
    partner = waiting.pop(0)
    pairs[uid] = partner
    pairs[partner] = uid
    p = users.get(partner, {})
    bot.send_message(uid, f"Stranger Mil Gaya!\nName: {p.get('name','?')}\nAge: {p.get('age','?')}\nGender: {p.get('gender','?')}\nCountry: {p.get('country','?')}\n\nAb chat kar", reply_markup=action_kb())
    bot.send_message(partner, "Stranger Mil Gaya! Ab chat kar", reply_markup=action_kb())

@bot.message_handler(commands=['start'])
def start(m):
    uid = m.from_user.id
    users[uid] = {"step": "name"}
    bot.send_message(uid, "Welcome to Stranger Talk\n\nStep 1/4\nTera naam kya hai?")

@bot.callback_query_handler(func=lambda c: c.data.startswith("AGE_"))
def age_cb(c):
    uid = c.from_user.id
    users[uid]["age"] = c.data.replace("AGE_", "")
    users[uid]["step"] = "gender"
    bot.answer_callback_query(c.id, "Age Save Ho Gayi")
    bot.send_message(uid, "Step 3/4\nGender select kar:", reply_markup=gender_kb())

@bot.callback_query_handler(func=lambda c: c.data.startswith("GENDER_"))
def gender_cb(c):
    uid = c.from_user.id
    users[uid]["gender"] = c.data.replace("GENDER_", "")
    users[uid]["step"] = "country"
    bot.answer_callback_query(c.id, "Gender Save Ho Gaya")
    bot.send_message(uid, "Step 4/4\nCountry select kar:", reply_markup=country_kb())

@bot.callback_query_handler(func=lambda c: c.data.startswith("COUNTRY_"))
def country_cb(c):
    uid = c.from_user.id
    users[uid]["country"] = c.data.replace("COUNTRY_", "")
    users[uid]["step"] = "done"
    bot.answer_callback_query(c.id, "Profile Complete")
    bot.send_message(uid, f"Profile Complete!\nName: {users[uid].get('name')}\nAge: {users[uid].get('age')}\nGender: {users[uid].get('gender')}\nCountry: {users[uid].get('country')}", reply_markup=action_kb())

@bot.callback_query_handler(func=lambda c: c.data == "SEARCH")
def search_cb(c):
    bot.answer_callback_query(c.id, "Searching...")
    do_search(c.from_user.id)

@bot.callback_query_handler(func=lambda c: c.data == "NEXT")
def next_cb(c):
    uid = c.from_user.id
    bot.answer_callback_query(c.id, "Next...")
    if uid in pairs:
        partner = pairs.pop(uid)
        pairs.pop(partner, None)
        bot.send_message(partner, "Stranger ne Next daba diya", reply_markup=action_kb())
    if uid in waiting:
        waiting.remove(uid)
    do_search(uid)

@bot.callback_query_handler(func=lambda c: c.data == "STOP")
def stop_cb(c):
    uid = c.from_user.id
    bot.answer_callback_query(c.id, "Stopped")
    if uid in pairs:
        partner = pairs.pop(uid)
        pairs.pop(partner, None)
        bot.send_message(partner, "Stranger ne Stop kar diya", reply_markup=action_kb())
        bot.send_message(uid, "Chat band ho gaya")
        return
    if uid in waiting:
        waiting.remove(uid)
    bot.send_message(uid, "Search band ho gaya")

@bot.message_handler(func=lambda m: True)
def chat(m):
    uid = m.from_user.id
    if uid in users and users[uid].get("step") == "name":
        users[uid]["name"] = m.text
        users[uid]["step"] = "age"
        bot.send_message(uid, "Step 2/4\nAge select kar:", reply_markup=age_kb())
        return
    if uid not in pairs:
        bot.send_message(uid, "Pehle /start kar aur profile bana, fir Search daba")
        return
    partner = pairs[uid]
    bot.send_message(partner, f"Stranger: {m.text}")

print("BOT ON HAI")
bot.infinity_polling(skip_pending=True)
