"""
Daily Motivation Bot — Telegram Bot
Sends motivational quotes, affirmations, and success tips.

Commands:
  /start        - Welcome message + quick help
  /quote        - Get a random motivational quote right now
  /affirmation  - Get a random affirmation right now
  /tip          - Get a random success tip right now
  /subscribe HH:MM  - Get a daily motivation message at this time (24h, server time / UTC by default)
  /unsubscribe  - Stop daily messages
  /status       - Check if you're subscribed and at what time

Setup:
  1. pip install -r requirements.txt
  2. Set your bot token:  export BOT_TOKEN="123456:ABC-your-token-from-BotFather"
  3. Run:  python bot.py
"""

import json
import logging
import os
import random
from datetime import time as dtime, datetime
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from content import QUOTES, AFFIRMATIONS, TIPS

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

DATA_FILE = Path(__file__).parent / "subscribers.json"


# ---------- Persistence helpers ----------

def load_subscribers() -> dict:
    if DATA_FILE.exists():
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}


def save_subscribers(subs: dict) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(subs, f, indent=2)


# ---------- Content helpers ----------

def random_message() -> str:
    """Build a single daily message combining a quote, affirmation, and tip."""
    return (
        f"🌟 *Quote of the day*\n{random.choice(QUOTES)}\n\n"
        f"💪 *Affirmation*\n{random.choice(AFFIRMATIONS)}\n\n"
        f"✅ *Success tip*\n{random.choice(TIPS)}"
    )


# ---------- Command handlers ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "👋 Welcome to *Daily Motivation Bot*!\n\n"
        "I can send you motivational quotes, affirmations, and success tips.\n\n"
        "*Commands:*\n"
        "/quote — a random quote right now\n"
        "/affirmation — a random affirmation right now\n"
        "/tip — a random success tip right now\n"
        "/subscribe HH:MM — get a daily message at this time (UTC), e.g. `/subscribe 08:00`\n"
        "/unsubscribe — stop daily messages\n"
        "/status — check your subscription"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


async def quote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(random.choice(QUOTES))


async def affirmation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(random.choice(AFFIRMATIONS))


async def tip(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(random.choice(TIPS))


async def send_daily_message(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Callback fired by the JobQueue for a single subscriber's daily job."""
    chat_id = context.job.chat_id
    await context.bot.send_message(
        chat_id=chat_id, text=random_message(), parse_mode="Markdown"
    )


def schedule_job(app: Application, chat_id: int, hour: int, minute: int) -> None:
    # Remove any existing job for this chat first (so re-subscribing replaces it)
    for job in app.job_queue.get_jobs_by_name(str(chat_id)):
        job.schedule_removal()

    app.job_queue.run_daily(
        send_daily_message,
        time=dtime(hour=hour, minute=minute),
        chat_id=chat_id,
        name=str(chat_id),
    )


async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id

    if not context.args:
        await update.message.reply_text(
            "Please include a time, e.g. `/subscribe 08:00` (24h format, UTC).",
            parse_mode="Markdown",
        )
        return

    time_str = context.args[0]
    try:
        parsed = datetime.strptime(time_str, "%H:%M")
    except ValueError:
        await update.message.reply_text(
            "That doesn't look like a valid time. Use HH:MM, e.g. `/subscribe 08:00`.",
            parse_mode="Markdown",
        )
        return

    hour, minute = parsed.hour, parsed.minute

    subs = load_subscribers()
    subs[str(chat_id)] = {"hour": hour, "minute": minute}
    save_subscribers(subs)

    schedule_job(context.application, chat_id, hour, minute)

    await update.message.reply_text(
        f"✅ Subscribed! You'll get a daily motivation message at {hour:02d}:{minute:02d} UTC.\n"
        "Use /unsubscribe to stop anytime."
    )


async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    subs = load_subscribers()

    if str(chat_id) in subs:
        del subs[str(chat_id)]
        save_subscribers(subs)
        for job in context.application.job_queue.get_jobs_by_name(str(chat_id)):
            job.schedule_removal()
        await update.message.reply_text("You've been unsubscribed. Come back anytime! 👋")
    else:
        await update.message.reply_text("You're not currently subscribed.")


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    subs = load_subscribers()
    sub = subs.get(str(chat_id))

    if sub:
        await update.message.reply_text(
            f"You're subscribed to daily messages at {sub['hour']:02d}:{sub['minute']:02d} UTC."
        )
    else:
        await update.message.reply_text(
            "You're not subscribed yet. Use /subscribe HH:MM to start."
        )


def restore_jobs(app: Application) -> None:
    """Re-create scheduled jobs for all saved subscribers on startup."""
    subs = load_subscribers()
    for chat_id_str, sub in subs.items():
        schedule_job(app, int(chat_id_str), sub["hour"], sub["minute"])
    logger.info("Restored %d subscriber job(s).", len(subs))


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit(
            "BOT_TOKEN environment variable not set. "
            "Get a token from @BotFather on Telegram and run:\n"
            '  export BOT_TOKEN="your-token-here"'
        )

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("quote", quote))
    app.add_handler(CommandHandler("affirmation", affirmation))
    app.add_handler(CommandHandler("tip", tip))
    app.add_handler(CommandHandler("subscribe", subscribe))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe))
    app.add_handler(CommandHandler("status", status))

    restore_jobs(app)

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
