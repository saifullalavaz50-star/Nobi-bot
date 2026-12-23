
import os
import re
import time
import tempfile
import threading
import telebot
import yt_dlp

# ========== TOKEN ==========
TOKEN = "9028360333:AAHUxvQk6rH6MkLJ3CBomp9gSZ6cAMhlGe8"

if not TOKEN or TOKEN == "PASTE_YOUR_NEW_BOT_TOKEN_HERE":
    raise SystemExit("Please enter Telegram bot token!")

bot = telebot.TeleBot(TOKEN)

# ========== CHANNELS ==========
# First two channels are compulsory.
# Third channel is optional.

CHANNELS = [
    "@nobiportal",
    "@botssnobi"
]

LINKS = [
    "https://t.me/nobiportal",
    "https://t.me/+aawCNG3m5884MDJl",
    "https://t.me/botssnobi"
]

lock = threading.Lock()
cooldowns = {}

# ========== JOIN BUTTONS ==========
def join_keyboard():
    kb = telebot.types.InlineKeyboardMarkup()

    kb.add(
        telebot.types.InlineKeyboardButton(
            "JOIN CHANNEL 1",
            url=LINKS[0]
        )
    )

    kb.add(
        telebot.types.InlineKeyboardButton(
            "JOIN CHANNEL 2",
            url=LINKS[2]
        )
    )

    kb.add(
        telebot.types.InlineKeyboardButton(
            "JOIN CHANNEL 3 (OPTIONAL)",
            url=LINKS[1]
        )
    )

    kb.add(
        telebot.types.InlineKeyboardButton(
            "VERIFY JOINED ✅",
            callback_data="verify"
        )
    )

    return kb

# ========== CHECK JOIN ==========
def is_joined(uid):
    for channel in CHANNELS:
        try:
            member = bot.get_chat_member(channel, uid)

            if member.status in (
                "member",
                "administrator",
                "creator"
            ):
                continue

            if member.status == "restricted" and member.is_member:
                continue

            return False

        except Exception as e:
            print("JOIN ERROR:", channel, e)
            return False

    return True

# ========== START ==========
@bot.message_handler(commands=["start"])
def start(message):
    name = message.from_user.first_name or "User"

    if is_joined(message.from_user.id):
        bot.reply_to(
            message,
            f"Welcome {name}!\n\n"
            "🔥 NOBI Instagram Downloader\n"
            "Instagram Reel link bhejo."
        )
    else:
        bot.reply_to(
            message,
            f"Welcome {name}!\n\n"
            "Pehle Channel 1 aur Channel 2 join karo.\n"
            "Channel 3 optional hai.",
            reply_markup=join_keyboard()
        )

# ========== VERIFY ==========
@bot.callback_query_handler(
    func=lambda c: c.data == "verify"
)
def verify(call):
    if is_joined(call.from_user.id):

        bot.answer_callback_query(
            call.id,
            "Verification successful!"
        )

        bot.edit_message_text(
            "✅ Verification successful!\n\n"
            "🔥 NOBI Instagram Downloader\n"
            "Ab Instagram Reel link bhejo.",
            call.message.chat.id,
            call.message.message_id
        )

    else:
        bot.answer_callback_query(
            call.id,
            "Channel 1 aur Channel 2 join karo!",
            show_alert=True
        )

# ========== INSTAGRAM DOWNLOAD ==========
@bot.message_handler(content_types=["text"])
def downloader(message):
    text = message.text or ""

    match = re.search(
        r"https?://(?:www\.)?instagram\.com/[^\s]+",
        text
    )

    if not match:
        return

    url = match.group(0).rstrip(".,)")

    uid = message.from_user.id

    if not is_joined(uid):
        bot.reply_to(
            message,
            "Pehle compulsory channels join karo!",
            reply_markup=join_keyboard()
        )
        return

    now = time.time()

    if now - cooldowns.get(uid, 0) < 30:
        bot.reply_to(
            message,
            "30 seconds wait karo."
        )
        return

    if not lock.acquire(blocking=False):
        bot.reply_to(
            message,
            "Download busy hai. Wait karo."
        )
        return

    cooldowns[uid] = now
    status = bot.reply_to(
        message,
        "⏳ Processing Reel..."
    )

    try:
        with tempfile.TemporaryDirectory() as folder:

            opts = {
                "format": "best[ext=mp4]/best",
                "outtmpl": folder + "/video.%(ext)s",
                "quiet": True,
                "noplaylist": True,
                "socket_timeout": 30
            }

            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(
                    url,
                    download=True
                )

                filename = ydl.prepare_filename(info)

            if not os.path.isfile(filename):
                files = [
                    f for f in os.listdir(folder)
                    if f.startswith("video.")
                ]

                if not files:
                    raise Exception("Video file not found")

                filename = os.path.join(folder, files[0])

            if os.path.getsize(filename) > 49 * 1024 * 1024:
                raise Exception(
                    "Video exceeds Telegram upload limit"
                )

            with open(filename, "rb") as video:
                bot.send_video(
                    message.chat.id,
                    video,
                    caption="🔥 NOBI DOWNLOADER"
                )

        bot.delete_message(
            message.chat.id,
            status.message_id
        )

    except Exception as e:
        print("DOWNLOAD ERROR:", repr(e))

        if "429" in str(e):
            reply = (
                "Instagram temporary limit laga raha hai. "
                "Baad mein try karo."
            )
        else:
            reply = (
                "Download failed. Public Reel link check karo."
            )

        bot.edit_message_text(
            reply,
            message.chat.id,
            status.message_id
        )

    finally:
        lock.release()

# ========== RUN ==========
print("NOBI BOT STARTED", flush=True)

bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)
