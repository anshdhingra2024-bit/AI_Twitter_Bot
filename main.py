import os
from dotenv import load_dotenv
from groq import Groq
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL")

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# Simple memory storage (per user)
user_memory = {}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    # Initialize memory for user
    if user_id not in user_memory:
        user_memory[user_id] = []

    # Add user message to memory
    user_memory[user_id].append({"role": "user", "content": user_message})

    try:
        # Send conversation to Groq
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a smart AI assistant for a company Telegram bot but you \n you usually talk in mix language hindi plus enlish that is indias town language "}
            ] + user_memory[user_id],
            model=MODEL,
        )

        bot_reply = chat_completion.choices[0].message.content

        # Add bot reply to memory
        user_memory[user_id].append({"role": "assistant", "content": bot_reply})

        # Limit memory (keep last 10 messages)
        user_memory[user_id] = user_memory[user_id][-10:]

        await update.message.reply_text(bot_reply)

    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)}")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
