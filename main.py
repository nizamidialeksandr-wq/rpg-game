from functions import *
from classes.Game import Game
from classes.Hero import Hero
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

load_dotenv() 
TOKEN = os.getenv("TG_BOT_TOKEN")

async def start(update: Update, context):
    await update.message.reply_text("Привет! Предлогаю сыграть в рпг игру. Используй команду /game чтобы начать свое приключение.")




async def attack(update: Update, context):
    await update.message.reply_text("""
вы атаковали протиника!
    """)


async def fight(update: Update, context):
    await update.message.reply_text("""
начинаеться битва!!!
твой первый враг - ...
выбери действие:
1.атаковать /attack
...
...
...

    """)


# ---------------------------------------

async def warrior(update: Update, context):
    await update.message.reply_text("""
это твои характеристики:
урон:
здоровье:
шанс крита:
шанс промоха по тебе:
теперь в битву /fight
    """)

async def wizard(update: Update, context):
    await update.message.reply_text("""
это твои характеристики:
урон:
здоровье:
шанс крита:
шанс промоха по тебе:
теперь в битву /fight                                   
    """)
                                                                # ГЕРОИ
async def elf(update: Update, context):
    await update.message.reply_text("""
это твои характеристики:
урон:
здоровье:
шанс крита:
шанс промоха по тебе:
теперь в битву /fight
    """)

async def assassin(update: Update, context):
    await update.message.reply_text("""
это твои характеристики:
урон:
здоровье:
шанс крита:
шанс промоха по тебе:
теперь в битву /fight
    """)
#------------------------------------

async def newgame(update: Update, context):

    heroes = "выберите персонажа"
    for i, hero in enumerate(Game.HEROES):
        heroes += f"\n{i} —  {hero.name}"

    await update.message.reply_text(
heroes
)


async def game(update: Update, context):
    await update.message.reply_text("""
Начать игру3213: /newgame
Загрузить игру: /loadgame
Настройки: /settings
    """)


async def echo(update: Update, context):
    player_id = int(update.message.text)
    template = Game.HEROES[player_id]
    hero = Hero(
        template.name,
        template.health,
        template.damage,
        template.crit_chance,
        template.miss_chance,
    )
    res_text = (f"Вы выбрали персонажа: {hero.name}")
    # hero.stats()
    await update.message.reply_text(res_text)


app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("game", game))
app.add_handler(CommandHandler("newgame", newgame))
# ---------------------
app.add_handler(CommandHandler("warrior", warrior))
app.add_handler(CommandHandler("wizard", wizard))
app.add_handler(CommandHandler("elf", elf))
app.add_handler(CommandHandler("assassin", assassin))
# ---------------------
app.add_handler(CommandHandler("fight", fight))
app.add_handler(CommandHandler("attack", attack))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

app.run_polling()


# def main():
#     show_main_menu()
#     choice = menu_choose()

#     if choice == 1:
#         print("Начали новую игру")
#         game = Game()
#         game.new_game()

#     elif choice == 2:
#         game = Game.load_game()
#         if game is None:
#             return main()          # сохранёнки нет — обратно в меню
#         game.continue_game()

#     elif choice == 3:
#         print("Настройки")

#     elif choice == 4:
#         print("Выход")

# main()


