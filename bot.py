
import os
import re
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError

TOKEN = os.getenv("BOT_TOKEN")

LINK_PATTERN = re.compile(
    r"(?i)(https?://\S+|www\.\S+|t\.me/\S+|"
    r"telegram\.me/\S+|(?:[a-z0-9-]+\.)+"
    r"(?:com|net|org|info|co|io|me|app|site|xyz|"
    r"online|shop|ke|so|uk|us)(?:/\S*)?)"
)

async def check_links(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.effective_message

    if not message or not message.from_user:
        return

    chat = update.effective_chat
    user = message.from_user

    # Do not moderate private chats
    if chat.type == "private":
        return

    # Protect group administrators and owner
    try:
        member = await chat.get_member(user.id)
        if member.status in ("administrator", "creator"):
            return
    except TelegramError:
        return

    text = message.text or message.caption or ""

    # Check normal URLs and hidden clickable links
    entities = message.entities or message.caption_entities or []

    has_link = bool(LINK_PATTERN.search(text))

    if not has_link:
        has_link = any(
            entity.type in ("url", "text_link")
            for entity in entities
        )

    if not has_link:
        return

    # Delete the link message
    try:
        await message.delete()
    except TelegramError:
        return

    # Warn the member
    try:
        warning = await context.bot.send_message(
            chat_id=chat.id,
            text=(
                f"⚠️ {user.mention_html()}, links are not allowed "
                "in this group!\n"
                "🛡️ Iskaabulo Security Bot"
            ),
            parse_mode="HTML"
        )

        await asyncio.sleep(10)
        await warning.delete()

    except TelegramError:
        pass


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(
        MessageHandler(filters.ALL, check_links)
    )

    print("Iskaabulo Security Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
