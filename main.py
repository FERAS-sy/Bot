import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from yt_dlp import YoutubeDL

# ========================
# بيانات البوت
# ========================
TOKEN = "8024366013:AAFBEV341PKd2cYgQ7jexoF6n37gq2Lx7fY"
ADMINS = [7473286060, 5497769888]  # ضع هنا كل معرفات الأدمن
DATA_FILE = "bot_data.json"

# ========================
# تحميل أو إنشاء ملف البيانات
# ========================
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
else:
    data = {"users": [], "channels": ["Syria_7X"]}
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ========================
# حفظ البيانات
# ========================
def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ========================
# التحقق من الاشتراك
# ========================
async def is_subscribed(user_id, context):
    try:
        for channel in data["channels"]:
            member = await context.bot.get_chat_member(f"@{channel}", user_id)
            if member.status not in ["member", "administrator", "creator"]:
                return False
        return True
    except:
        return False

# ========================
# تحميل الفيديو
# ========================
def download_video(url):
    ydl_opts = {
        'outtmpl': 'video.%(ext)s',
        'format': 'best',
        'noplaylist': True,
        'quiet': True
    }
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

# ========================
# أوامر البوت
# ========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in data["users"]:
        data["users"].append(user_id)
        save_data()

    if user_id not in ADMINS:
        subscribed = await is_subscribed(user_id, context)
        if not subscribed:
            channels_list = "\n".join([f"@{c}" for c in data["channels"]])
            await update.message.reply_text(f"🚫 يجب الاشتراك في القنوات التالية لاستخدام البوت:\n{channels_list}")
            return

    await update.message.reply_text("""مِࢪحِبَاެ عَࢪ࣪يَࢪ࣪يَ👋.
اެنِتَ اެݪاެنِ فَيَ اެسِࢪعَ بَۅٛتَ ݪݪتَحِمِيَݪ مِنِ جَمِيَعَ اެݪمِۅٛاقِعَ .

- لتحميل من تيك توك فقط ارسل رابط المنشور .👁‍🗨

- لتحميل فديو وصور من انستا فقط ارسل رابط المنشور او يوزر الحساب .📲

- لتحميل من يوتيوب ارسل اسم الاغنيه او رابط 🎙 .

- للتحميل من اي برنامج فقط ارسل الرابط وتدلل🗿.

بوتنا بدون حقوق ^← @MOKAF700 »»» @XS5_S
""")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in ADMINS:
        subscribed = await is_subscribed(user_id, context)
        if not subscribed:
            channels_list = "\n".join([f"@{c}" for c in data["channels"]])
            await update.message.reply_text(f"🚫 يجب الاشتراك في القنوات التالية لاستخدام البوت:\n{channels_list}")
            return

    url = update.message.text.strip()
    await update.message.reply_text("⏳ جاري التحميل...")

    try:
        file_path = download_video(url)
        await update.message.reply_video(video=open(file_path, "rb"))
        os.remove(file_path)
    except Exception as e:
        await update.message.reply_text(f"⚠️ حدث خطأ: {e}")

# ========================
# لوحة التحكم
# ========================
async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMINS:
        return
    users_count = len(data["users"])
    channels_list = "\n".join([f"@{c}" for c in data["channels"]])
    await update.message.reply_text(
        f"📊 إحصائيات البوت:\n"
        f"- عدد المستخدمين: {users_count}\n"
        f"- القنوات:\n{channels_list}\n\n"
        "🛠 أوامر الإدارة:\n"
        "/addchannel <username> - إضافة قناة\n"
        "/removechannel <username> - حذف قناة"
    )

async def add_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMINS:
        return
    if not context.args:
        await update.message.reply_text("❌ يرجى كتابة اسم القناة بعد الأمر.")
        return
    channel = context.args[0].replace("@", "")
    if channel not in data["channels"]:
        data["channels"].append(channel)
        save_data()
        await update.message.reply_text(f"✅ تم إضافة القناة @{channel}")
    else:
        await update.message.reply_text("⚠️ القناة موجودة بالفعل.")

async def remove_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMINS:
        return
    if not context.args:
        await update.message.reply_text("❌ يرجى كتابة اسم القناة بعد الأمر.")
        return
    channel = context.args[0].replace("@", "")
    if channel in data["channels"]:
        data["channels"].remove(channel)
        save_data()
        await update.message.reply_text(f"🗑 تم حذف القناة @{channel}")
    else:
        await update.message.reply_text("⚠️ القناة غير موجودة.")

# ========================
# تشغيل البوت
# ========================
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("panel", panel))
    app.add_handler(CommandHandler("addchannel", add_channel))
    app.add_handler(CommandHandler("removechannel", remove_channel))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))

    app.run_polling()