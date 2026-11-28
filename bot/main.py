import logging
from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from bot.config import BOT_TOKEN, TARGET_CHANNEL_ID
from bot.handlers import start, latest, button_callback, subscribe, unsubscribe
from bot.scraper import fetch_latest_posts, extract_links_from_post
from bot import database as db

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

async def broadcast_new_posts(context):
    """Background job to check for new posts and broadcast them."""
    try:
        posts = await fetch_latest_posts()
    except Exception as e:
        logging.error(f"RSS fetch failed in job: {e}")
        return

    subscribers = db.get_all_subscribers()
    if not subscribers and not TARGET_CHANNEL_ID:
        return

    for post in posts:
        if db.is_post_sent(post["link"]):
            continue

        # Optionally fetch full links for the broadcast
        try:
            links = await extract_links_from_post(post["link"])
        except Exception:
            links = {"magnets": [], "direct_links": [], "quality": None, "size": None}

        text = f"🆕 **{post['title']}**\n"
        if links.get("quality"): text += f"🎞 Quality: {links['quality']}\n"
        if links.get("size"): text += f"💾 Size: {links['size']}\n"
        if links.get("magnets"):
            text += f"\n🧲 Magnet: `{links['magnets'][0]}`\n"
        text += f"\n🔗 [Source Post]({post['link']})"

        # Send to channel
        if TARGET_CHANNEL_ID:
            try:
                await context.bot.send_message(TARGET_CHANNEL_ID, text, parse_mode="Markdown", disable_web_page_preview=True)
            except Exception as e:
                logging.error(f"Channel send failed: {e}")

        # Send to subscribers
        for chat_id in subscribers:
            try:
                await context.bot.send_message(chat_id, text, parse_mode="Markdown", disable_web_page_preview=True)
            except Exception as e:
                logging.warning(f"Failed to send to {chat_id}: {e}")

        db.mark_post_sent(post["link"])

def main():
    db.init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("latest", latest))
    app.add_handler(CommandHandler("subscribe", subscribe))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe))
    app.add_handler(CallbackQueryHandler(button_callback))

    # Background job: run every 10 minutes
    job_queue = app.job_queue
    job_queue.run_repeating(broadcast_new_posts, interval=600, first=10)

    logging.info("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
