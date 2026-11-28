from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from bot.scraper import fetch_latest_posts, extract_links_from_post
from bot import database as db

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 **1TamilMV Advanced Bot**\n\n"
        "I can fetch the latest releases and extract magnet/direct links.\n\n"
        "**Commands:**\n"
        "/latest - Show the 5 newest posts\n"
        "/subscribe - Get auto-updates here\n"
        "/unsubscribe - Stop auto-updates",
        parse_mode="Markdown"
    )

async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("⏳ Fetching latest posts...")
    try:
        posts = await fetch_latest_posts()
    except Exception as e:
        await msg.edit_text(f"❌ Failed to fetch RSS: `{e}`", parse_mode="Markdown")
        return

    if not posts:
        await msg.edit_text("No posts found in the feed.")
        return

    for post in posts[:5]:
        # Provide a button to fetch links for this specific post
        keyboard = [[InlineKeyboardButton("🔗 Get Links", callback_data=f"fetch|{post['link']}")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = f"**{post['title']}**\n_Published: {post.get('published', 'N/A')}_"
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("fetch|"):
        post_url = data.split("|", 1)[1]
        await query.edit_message_text("🔎 Scanning post for links...")

        try:
            links = await extract_links_from_post(post_url)
        except Exception as e:
            await query.edit_message_text(f"❌ Scraping failed: `{e}`", parse_mode="Markdown")
            return

        response_parts = [f"📄 **Source:** {post_url}"]
        if links["quality"]: response_parts.append(f"🎞 **Quality:** {links['quality']}")
        if links["size"]: response_parts.append(f"💾 **Size:** {links['size']}")

        if links["magnets"]:
            response_parts.append("\n🧲 **Magnet Links:**")
            for m in links["magnets"][:5]:  # Limit to 5 to avoid spam
                response_parts.append(f"`{m}`")

        if links["direct_links"]:
            response_parts.append("\n⬇️ **Direct Download Links:**")
            for d in links["direct_links"][:5]:
                response_parts.append(d)

        if len(response_parts) == 1:
            response_parts.append("\n_No magnet or direct links found on the page._")

        await query.edit_message_text("\n".join(response_parts), parse_mode="Markdown", disable_web_page_preview=True)

async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db.add_subscription(update.effective_chat.id)
    await update.message.reply_text("✅ Subscribed! You will receive new posts automatically.")

async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db.remove_subscription(update.effective_chat.id)
    await update.message.reply_text("🔕 Unsubscribed from auto-updates.")
