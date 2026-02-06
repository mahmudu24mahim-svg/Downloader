import os
import telebot
import yt_dlp
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================= CONFIG =================
BOT_TOKEN = "8107671709:AAFoBruDPREO8xpfvjp7sS5REXbQlRT4vFQ"
FORCE_CHANNEL = "@mbtcyber"
DOWNLOAD_DIR = "downloads"
USERS_FILE = "users.txt"

WELCOME_GIF = "https://media.giphy.com/media/qgQUggAC3Pfv687qPC/giphy.gif"

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

user_platform = {}

# ================= USER SYSTEM =================
def save_user(user_id):
    if not os.path.exists(USERS_FILE):
        open(USERS_FILE, "w").close()

    with open(USERS_FILE, "r") as f:
        users = f.read().splitlines()

    if str(user_id) not in users:
        with open(USERS_FILE, "a") as f:
            f.write(str(user_id) + "\n")

def total_users():
    if not os.path.exists(USERS_FILE):
        return 0
    with open(USERS_FILE, "r") as f:
        return len(f.read().splitlines())

# ================= FORCE JOIN =================
def is_joined(user_id):
    try:
        member = bot.get_chat_member(FORCE_CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

# ================= MENUS =================
def main_menu():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("📘 Facebook", callback_data="fb"),
        InlineKeyboardButton("▶️ YouTube", callback_data="yt"),
        InlineKeyboardButton("📸 Instagram", callback_data="ig"),
    )
    kb.add(
        InlineKeyboardButton("📊 Status", callback_data="status"),
        InlineKeyboardButton("🆘 Support", callback_data="support"),
    )
    return kb

def back_menu():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("⬅️ Back to Menu", callback_data="back"))
    return kb

# ================= START / WELCOME =================
@bot.message_handler(commands=["start"])
def start(msg):
    if not is_joined(msg.from_user.id):
        bot.reply_to(
            msg,
            f"🚫 *Access Denied*\n\n"
            f"Please join {FORCE_CHANNEL}\n"
            f"Then press /start again."
        )
        return

    save_user(msg.from_user.id)

    bot.send_animation(
        msg.chat.id,
        WELCOME_GIF,
        caption=(
            "👋 *Welcome!*\n\n"
            "🎬 *All-in-One Video Downloader*\n\n"
            "Choose a platform below 👇"
        ),
        reply_markup=main_menu()
    )

# ================= BUTTON HANDLER =================
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.from_user.id

    if not is_joined(user_id):
        bot.send_message(
            call.message.chat.id,
            f"🚫 Join {FORCE_CHANNEL} to use this bot."
        )
        return

    # ---- PLATFORM SELECT ----
    if call.data in ["fb", "yt", "ig"]:
        user_platform[user_id] = call.data

        platform_name = {
            "fb": "Facebook",
            "yt": "YouTube",
            "ig": "Instagram"
        }[call.data]

        bot.send_message(
            call.message.chat.id,
            f"🔗 *{platform_name} Video*\n\n"
            f"Send the video link below 👇",
            reply_markup=back_menu()
        )

    # ---- BACK TO MENU ----
    elif call.data == "back":
        user_platform.pop(user_id, None)
        bot.send_message(
            call.message.chat.id,
            "🏠 *Main Menu*\n\nSelect a platform:",
            reply_markup=main_menu()
        )

    # ---- STATUS ----
    elif call.data == "status":
        bot.send_message(
            call.message.chat.id,
            f"📊 *Bot Status*\n\n"
            f"👥 Users: `{total_users()}`\n"
            f"⚡ Speed: Fast\n"
            f"✅ Bot: Online",
            reply_markup=back_menu()
        )

    # ---- SUPPORT ----
    elif call.data == "support":
        bot.send_message(
            call.message.chat.id,
            "🆘 *Support*\n\n"
            "For help contact:\n"
            "@yourusername",
            reply_markup=back_menu()
        )

# ================= DOWNLOAD =================
@bot.message_handler(func=lambda m: m.from_user.id in user_platform)
def download_video(msg):
    if not is_joined(msg.from_user.id):
        bot.reply_to(msg, f"🚫 Join {FORCE_CHANNEL} first.")
        return

    status_msg = bot.reply_to(msg, "⏳ *Downloading... Please wait*")

    ydl_opts = {
        "format": "mp4",
        "outtmpl": f"{DOWNLOAD_DIR}/%(title)s.%(ext)s",
        "quiet": True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(msg.text)
            file_path = ydl.prepare_filename(info)

        with open(file_path, "rb") as video:
            bot.send_video(
                msg.chat.id,
                video,
                caption="✅ *Download Complete*",
                reply_markup=back_menu()
            )

        os.remove(file_path)
        bot.delete_message(msg.chat.id, status_msg.message_id)

    except:
        bot.edit_message_text(
            "❌ *Failed to download video*",
            msg.chat.id,
            status_msg.message_id
        )

# ================= RUN =================
print("Bot is running...")
bot.infinity_polling(skip_pending=True)
