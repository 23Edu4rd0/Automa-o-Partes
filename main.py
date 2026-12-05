import os
from dotenv import load_dotenv

import pandas as pd
import telebot
from telebot.types import BotCommand, ReplyKeyboardMarkup, KeyboardButton

from services.services import get_this_week_designation

load_dotenv()
bot = telebot.TeleBot(str(os.getenv("TELEGRAM_BOT_KEY")))

bot.set_my_commands(
    [
        BotCommand("semana", "Ver a designação da semana (ou /semana 15/11/26)"),
        BotCommand("help", "Como usar o bot"),
    ]
)


def build_main_keyboard():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton("/semana"), KeyboardButton("/help"))
    return keyboard


@bot.message_handler(commands=["start", "help"])
def help_command(msg: telebot.types.Message):
    bot.reply_to(
        msg,
        "Comandos:\n"
        "/semana - designação da semana atual\n"
        "/semana 15/11/26 - designação da semana dessa data",
        reply_markup=build_main_keyboard(),
    )


@bot.message_handler(commands=["semana"])
def get_designations(msg: telebot.types.Message):
    command_parts = msg.text.split(maxsplit=1)

    if len(command_parts) == 1:
        query_data = None
    else:
        query_data = pd.to_datetime(
            command_parts[1].strip(), format="%d/%m/%y", errors="coerce"
        )
        if pd.isna(query_data):
            bot.reply_to(msg, "Data inválida. Use o formato: /semana 15/11/26")
            return

    bot.reply_to(msg, get_this_week_designation(query_data))


bot.infinity_polling()
