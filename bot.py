

import os
import json
import statistics
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
DATA_FILE = "history.json"


def load_history():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_history(history):
    with open(DATA_FILE, "w") as f:
        json.dump(history, f)


history = load_history()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✈️ WELCOME TO AVIATOR ANALYSER!\n\n"
        "Commands:\n"
        "/add 2.50 - Record a result\n"
        "/stats - View statistics\n"
        "/history - Recent results\n"
        "/help - Show commands\n\n"
        "This bot analyses past results, "
        "not future crash outcomes."
    )


async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Example: /add 2.50")
        return

    try:
        value = float(context.args[0])

        if not 1.0 <= value <= 100000:
            raise ValueError

        history.append(value)
        save_history(history)

        await update.message.reply_text(
            f"✅ Recorded: {value:.2f}x"
        )

    except ValueError:
        await update.message.reply_text(
            "Enter a valid multiplier, e.g. /add 2.50"
        )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not history:
        await update.message.reply_text(
            "No results recorded yet. Use /add 2.50"
        )
        return

    average = statistics.mean(history)
    median = statistics.median(history)

    low = sum(x < 2 for x in history)
    high = sum(x >= 2 for x in history)

    await update.message.reply_text(
        "📊 AVIATOR STATISTICS\n\n"
        f"Total rounds: {len(history)}\n"
        f"Average: {average:.2f}x\n"
        f"Median: {median:.2f}x\n"
        f"Below 2x: {low}\n"
        f"2x or above: {high}\n\n"
        "Past results do not predict future rounds."
    )


async def show_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not history:
        await update.message.reply_text("No history available.")
        return

    recent = history[-15:]

    await update.message.reply_text(
        "📜 RECENT RESULTS\n\n" +
        "\n".join(f"{i+1}. {x:.2f}x" for i, x in enumerate(recent))
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/start - Start bot\n"
        "/add 2.50 - Record multiplier\n"
        "/stats - Statistics\n"
        "/history - Recent results\n"
        "/help - Help"
    )


def main():
    if not TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("history", show_history))
    app.add_handler(CommandHandler("help", help_command))

    print("Aviator bot is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
