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
    username = p[1].strip().replace("@", "").replace("https://instagram.com/", "").replace("/", "")
    bot.reply_to(m, f"@{username} ko dhoondh raha hun... ⏳")
    try:
        profile = instaloader.Profile.from_username(L.context, username)
        msg = f"📸 *INSTA INFO*\n\n👤 Name: {profile.full_name}\n🔹 Username: @{profile.username}\n🆔 ID: {profile.userid}\n✅ Verified: {'Yes' if profile.is_verified else 'No'}\n🔒 Private: {'Yes' if profile.is_private else 'No'}\n👥 Followers: {profile.followers}\n👤 Following: {profile.followees}\n📸 Posts: {profile.mediacount}\n📝 Bio: {profile.biography or '-'}"
        bot.send_message(m.chat.id, msg, parse_mode="Markdown")
        # Profile photo bhej dega
        try:
            bot.send_photo(m.chat.id, profile.profile_pic_url,