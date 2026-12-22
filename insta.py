import telebot
import instaloader

TOKEN = "9028360333:AAHUxvQk6rH6MkLJ3CBomp9gSZ6cAMhlGe8"
bot = telebot.TeleBot(TOKEN)
L = instaloader.Instaloader()
L.context.user_agent = "Mozilla/5.0"

@bot.message_handler(commands=['start'])
def start(m):
    bot.reply_to(m, "📸 Insta Bot ON hai\n\n/insta missss.anaya aise bhejo")

@bot.message_handler(commands=['insta'])
def insta(m):
    p = m.text.split()
    if len(p) < 2:
        bot.reply_to(m, "Username daal bhai! /insta missss.anaya")
        return
    username = p[1].strip().replace("@", "").replace("https://instagram.com/", "").replace("instagram.com/", "").split("/")[0]
    bot.reply_to(m, f"@{username} ko dhoondh raha hun... ⏳")
    try:
        profile = instaloader.Profile.from_username(L.context, username)
        msg = f"📸 *INSTA INFO*\n\n👤 Name: {profile.full_name}\n👤 Username: @{profile.username}\n👥 Followers: {profile.followers}\n👥 Following: {profile.followees}\n📸 Posts: {profile.mediacount}\n🔒 Private: {profile.is_private}\n📝 Bio: {profile.biography}"
        bot.send_message(m.chat.id, msg, parse_mode="Markdown")
        bot.send_photo(m.chat.id, profile.profile_pic_url, caption="Ye rahi profile photo")
    except Exception as e:
        bot.reply_to(m, "Username nahi mila bhai 😅")

print("Bot chal gaya...")
bot.polling(none_stop=True)
