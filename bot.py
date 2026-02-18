import os
import openai
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ADMIN_ID = 7778881645   # ← ВСТАВЬ СВОЙ TELEGRAM ID

openai.api_key = OPENAI_API_KEY

memory = {}

# 🔐 Проверка доступа
def is_allowed(user_id):
    return user_id == ADMIN_ID

# 🧠 ChatGPT ответ
async def ask_gpt(user_id, text):
    if user_id not in memory:
        memory[user_id] = []

    memory[user_id].append({"role": "user", "content": text})

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=memory[user_id],
    )

    reply = response.choices[0].message.content
    memory[user_id].append({"role": "assistant", "content": reply})

    return reply

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        return
    await update.message.reply_text("Привет! Я твой личный ИИ-бот HTB 🤖")

# 📊 Админ
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        return
    users = len(memory)
    await update.message.reply_text(f"Пользователей в памяти: {users}")

# 💬 Текст
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        return

    text = update.message.text
    reply = await ask_gpt(user_id, text)
    await update.message.reply_text(reply)

# 📎 Фото
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        return

    await update.message.reply_text("Фото получено 📷")

# 🎙 Голос
async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        return

    await update.message.reply_text("Голос получен 🎙")

# 📁 Файлы
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        return

    await update.message.reply_text("Файл получен 📁")

# 🚀 Запуск
app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("admin", admin))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(MessageHandler(filters.VOICE, handle_voice))
app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

app.run_polling()
