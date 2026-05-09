# =========================================
# TELEGRAM AI CODE BOT
# OPENROUTER + STICKER + CODE FORMAT
# =========================================

# pip install -r requirements.txt

import os
import re
import html
import requests

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# =========================================
# ENV
# =========================================

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# =========================================
# SETTINGS
# =========================================

MODEL = "openai/gpt-4.1-mini"

WAIT_STICKER_ID = "CAACAgIAAxkBAAFJMLxp_2-dHcXZ-YNKwhtn2R7Kb6F64gACz5UAAoK8mUv27BlczeJk_TsE"

SYSTEM_PROMPT = """
You are an elite programming AI.

User sends prompt.

Rules:
1. First write short explanation
2. Then write only code
3. Code must be professional
4. Separate explanation and code
5. Code must be complete
6. Always use markdown code block
"""

# =========================================
# OPENROUTER REQUEST
# =========================================

def ask_ai(user_prompt):

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://openrouter.ai",
        "X-Title": "Telegram AI Code Bot"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    }

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=120
    )

    data = response.json()

    if "choices" not in data:
        return f"OpenRouter Error:\n{data}"

    return data["choices"][0]["message"]["content"]


# =========================================
# CODE PARSER
# =========================================

def extract_code(text):

    pattern = r"```(\w+)?\n([\s\S]*?)```"

    match = re.search(pattern, text)

    if not match:
        return text, None, None

    language = match.group(1)

    code = match.group(2)

    explanation = re.sub(pattern, "", text).strip()

    return explanation, code, language


# =========================================
# START
# =========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    msg = """
🤖 AI CODE BOT

Imkoniyatlar:

✅ OpenRouter AI
✅ Kod yozish
✅ Kod va sharh alohida
✅ Sticker loading
✅ Syntax format
✅ Railway deploy ready

Prompt yuboring.
"""

    await update.message.reply_text(msg)


# =========================================
# HELP
# =========================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    txt = """
📌 Misollar:

• python kalkulyator yarat
• html login page yoz
• ai chat bot yarat
• telegram userbot yoz
• flask api yarat
"""

    await update.message.reply_text(txt)


# =========================================
# MAIN MESSAGE
# =========================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_text = update.message.text

    # =========================
    # LOADING
    # =========================

    sticker_message = await update.message.reply_sticker(
        WAIT_STICKER_ID
    )

    loading_message = await update.message.reply_text(
        "⚡ AI kod yozmoqda..."
    )

    try:

        ai_response = ask_ai(user_text)

        explanation, code, language = extract_code(ai_response)

        # delete loading
        try:
            await sticker_message.delete()
            await loading_message.delete()
        except:
            pass

        # =========================
        # EXPLANATION
        # =========================

        if explanation:

            await update.message.reply_text(
                f"📝 Sharh:\n\n{explanation}"
            )

        # =========================
        # CODE
        # =========================

        if code:

            escaped_code = html.escape(code)

            lang = language if language else ""

            formatted = (
                f"💻 Kod:\n\n"
                f"<pre><code class=\"language-{lang}\">"
                f"{escaped_code}"
                f"</code></pre>"
            )

            # Telegram limit
            if len(formatted) > 4000:

                parts = [
                    escaped_code[i:i+3500]
                    for i in range(0, len(escaped_code), 3500)
                ]

                for part in parts:

                    await update.message.reply_text(
                        f"<pre>{part}</pre>",
                        parse_mode="HTML"
                    )

            else:

                await update.message.reply_text(
                    formatted,
                    parse_mode="HTML"
                )

        else:

            await update.message.reply_text(
                ai_response
            )

    except Exception as e:

        try:
            await sticker_message.delete()
            await loading_message.delete()
        except:
            pass

        await update.message.reply_text(
            f"❌ Xato:\n\n{e}"
        )


# =========================================
# MAIN
# =========================================

def main():

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("help", help_command)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("BOT ISHGA TUSHDI")

    app.run_polling()


# =========================================
# RUN
# =========================================

if __name__ == "__main__":
    main()