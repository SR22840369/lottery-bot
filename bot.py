import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "9094713293:AAG4hlBFR9ZJphLAC4D-gsD9YVqyaS3FmZE"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Vanakkam! 🙏 Lottery Results Bot-ku welcome!\n\n/check - Result paaka\n/prize - Prize details\n/help - Help")

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎰 *Today Result:*\n\nInniku result innum varala da! 3 Mani ku varum, appo /check pannu!", parse_mode="Markdown")

async def prize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🏆 *Prize Details:*\n\n1st Prize: 1 Crore\n2nd Prize: 10 Lakhs\n3rd Prize: 5000", parse_mode="Markdown")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Commands:\n/start - Start\n/check - Result\n/prize - Prize\n/share - Share")

async def share(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Share pannunga friends-ku! @LotteryResultzBot")

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check", check))
    app.add_handler(CommandHandler("prize", prize))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("share", share))
    print("Bot Started!")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
