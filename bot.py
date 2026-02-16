"""
КОРЕКС СПБ — Telegram Bot для приёма заявок
============================================
Запуск:  python bot.py
Требует: pip install python-telegram-bot==21.9
"""

import logging
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# ──────────────────────────────────────────
# НАСТРОЙКИ — заполни перед запуском
# ──────────────────────────────────────────

BOT_TOKEN   = "8219674854:AAGCNYvfe9ELS7uVmhEoAMCV_r78WE2b_vE"
CHAT_ID     = "-1003863224008"

# ──────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Шаги диалога
NAME, CONTACT, COUNTRY, BUDGET, COMMENT = range(5)

COUNTRIES_KB = [["🇰🇷 Корея", "🇨🇳 Китай", "🇯🇵 Япония"],
                ["🌍 Лучшее предложение"]]

# ─── /start ───────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "👋 Привет! Это бот КОРЕКС Санкт‑Петербург.\n\n"
        "Я помогу оформить заявку на автомобиль из Кореи, Китая или Японии.\n\n"
        "Как вас зовут?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return NAME

# ─── Имя ──────────────────────────────────
async def get_name(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    ctx.user_data["name"] = update.message.text.strip()
    await update.message.reply_text(
        f"Приятно познакомиться, {ctx.user_data['name']}! 👌\n\n"
        "Укажите телефон или Telegram/WhatsApp для связи:"
    )
    return CONTACT

# ─── Контакт ──────────────────────────────
async def get_contact(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    ctx.user_data["contact"] = update.message.text.strip()
    await update.message.reply_text(
        "Из какой страны хотите автомобиль?",
        reply_markup=ReplyKeyboardMarkup(COUNTRIES_KB, resize_keyboard=True),
    )
    return COUNTRY

# ─── Страна ───────────────────────────────
async def get_country(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    ctx.user_data["country"] = update.message.text.strip()
    await update.message.reply_text(
        "Ваш бюджет? (например: до 2 500 000 ₽)",
        reply_markup=ReplyKeyboardRemove(),
    )
    return BUDGET

# ─── Бюджет ───────────────────────────────
async def get_budget(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    ctx.user_data["budget"] = update.message.text.strip()
    await update.message.reply_text(
        "Расскажите подробнее о желаемом автомобиле:\n"
        "марка, модель, год, комплектация — что важно для вас?\n\n"
        "(или напишите «—» если пока не знаете)"
    )
    return COMMENT

# ─── Комментарий + отправка заявки ────────
async def get_comment(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    ctx.user_data["comment"] = update.message.text.strip()
    d = ctx.user_data
    user = update.effective_user

    # Сообщение клиенту
    await update.message.reply_text(
        "✅ Заявка принята!\n\n"
        "Менеджер КОРЕКС Санкт‑Петербург свяжется с вами в ближайшее время.\n\n"
        "📞 +7 911 173‑85‑35\n"
        "🕐 Ежедневно 09:00–21:00",
        reply_markup=ReplyKeyboardRemove(),
    )

    # Уведомление менеджеру
    tg_link = f"@{user.username}" if user.username else f"tg://user?id={user.id}"
    msg = (
        "🚗 *Новая заявка с сайта КОРЕКС СПБ*\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Имя:* {d['name']}\n"
        f"📱 *Контакт:* {d['contact']}\n"
        f"🌏 *Страна:* {d['country']}\n"
        f"💰 *Бюджет:* {d['budget']}\n"
        f"📝 *Пожелания:* {d['comment']}\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 Telegram клиента: {tg_link}"
    )

    await ctx.bot.send_message(
        chat_id=CHAT_ID,
        text=msg,
        parse_mode="Markdown",
    )

    logger.info(f"Новая заявка от {d['name']} ({d['contact']})")
    return ConversationHandler.END

# ─── Отмена ───────────────────────────────
async def cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Окей, отменено. Напишите /start чтобы начать заново.",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END

# ─── Неожиданный ввод ─────────────────────
async def fallback(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Напишите /start чтобы оформить заявку."
    )

# ─── Запуск ───────────────────────────────
def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME:    [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            CONTACT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_contact)],
            COUNTRY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_country)],
            BUDGET:  [MessageHandler(filters.TEXT & ~filters.COMMAND, get_budget)],
            COMMENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_comment)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback))

    logger.info("✅ Бот запущен. Ожидаю заявки...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
