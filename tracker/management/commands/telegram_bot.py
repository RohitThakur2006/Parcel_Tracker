import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from asgiref.sync import sync_to_async
from tracker.one_time_run import fetch_and_process_tracking
from django.core.management.base import BaseCommand


load_dotenv()
BOT_TOKEN=os.getenv("TELEGRAM_BOT")

async def track_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Please provide a valid tracking number! Example: /track PT123456")
    
    tracking_number=context.args[0]

    await update.message.reply_text(f"Tracking Your Parcel {tracking_number} .... This might take some time so hang on tight")

    async_scraper=sync_to_async(fetch_and_process_tracking)
    scraped_data=await async_scraper(tracking_number) 

    if "error" in scraped_data:
        return await update.message.reply_text(f"{scraped_data['error']}")
    
    final_message = (
        f"📦 Your package is: {scraped_data['latest_update']}\n"
        f"📍 And is at: {scraped_data['location']}\n"
        f"🕒 Scanned at: {scraped_data['date_time']}\n"
        f"🎯 Expected Delivery: {scraped_data['expected_delivery']}\n"
        f"🚚 Courier: {scraped_data['courier_service_name']}"
    )
    
    await update.message.reply_text(final_message)


class Command(BaseCommand):
    help = 'Starts the Telegram Bot'

    def handle(self, *args, **kwargs):
        self.stdout.write("🤖 Starting the Telegram bot...")
        
        # We put our bot building code right here!
        app = Application.builder().token(BOT_TOKEN).build()
        app.add_handler(CommandHandler("track", track_command))
        app.run_polling()