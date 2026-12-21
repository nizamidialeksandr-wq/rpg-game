from functions import *
from classes.Game import Game
from classes.Hero import Hero
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
import sqlite3
from pprint import pprint
from classes.Enemy import Enemy

DB = "game.db"


def init_db():




    conn = sqlite3.connect(DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            chat_id INTEGER NOT NULL,
            hero_id INTEGER ,
            enemy_id INTEGER ,
            enemy_index INTEGER
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS hero (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            health INTEGER NOT NULL,
            damage INTEGER NOT NULL,
            crit_chance INTEGER NOT NULL,
            miss_chance INTEGER NOT NULL,
            level INTEGER NOT NULL,
            gold INTEGER 
        )
    """)



    conn.execute("""
        CREATE TABLE IF NOT EXISTS enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            health INTEGER NOT NULL,
            damage_min INTEGER NOT NULL,
            damage_max INTEGER NOT NULL,
            crit_chance INTEGER NOT NULL,
            miss_chance INTEGER NOT NULL,
            exp INTEGER NOT NULL,
            gold INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

load_dotenv() 
TOKEN = os.getenv("TG_BOT_TOKEN")

async def start(update: Update, context):
    await update.message.reply_text("Привет! Предлогаю сыграть в рпг игру. Используй команду /game чтобы начать свое приключение.")

async def heal(update: Update, context):

    chat = update.effective_chat
    user = update.effective_user 

    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row

        current_game = conn.execute(
            "SELECT * FROM games WHERE chat_id = ? and user_id = ?", (chat.id, user.id)
        ).fetchone()
        hero = conn.execute(
            "SELECT * FROM hero WHERE id = ?", (current_game['hero_id'],)
            # "SELECT * FROM hero",
        ).fetchone()
        conn.commit()
        hero_health = hero["health"] + 30
        res_text = f"Вы излечились на 30 хп Ваше здоровье:{hero_health}"
        conn.execute(
            "UPDATE hero SET health = ?  WHERE id = ?",(hero_health, hero["id"])
        )
        conn.commit()


    finally:
        conn.close()
    await update.message.reply_text(res_text)


    await enemy_turn(update, context)




async def enemy_turn(update: Update, context):
    chat = update.effective_chat
    user = update.effective_user 
    res_txt = ""
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row

        current_game = conn.execute(
            "SELECT * FROM games WHERE chat_id = ? and user_id = ?", (chat.id, user.id)
        ).fetchone()
        hero = conn.execute(
            "SELECT * FROM hero WHERE id = ?", (current_game['hero_id'],)
            # "SELECT * FROM hero",
        ).fetchone()
        cur = conn.execute("SELECT * FROM enemies WHERE id = ?", (current_game["enemy_id"],))   
        enemy = cur.fetchone()

        
        is_miss = chance(hero["miss_chance"])
        hero_health = hero["health"]
        is_crit = chance(enemy["crit_chance"])


        if is_miss:
            res_txt += "Противник не попал по вам"
        else:
            
            if is_crit:
                krit_coef = random_crit()
            else:
                krit_coef = 1

            hero_health = hero["health"]
            damage = random.randint(enemy["damage_min"], enemy["damage_max"]) * krit_coef
            hero_health -= damage
            res_txt += f"{enemy["name"]} нанес {damage} урона\n"

        conn.execute(
            "UPDATE hero SET health = ? WHERE id = ?", (hero_health, hero["id"])
        )
        conn.commit()

    finally:
        conn.close()
                    # ___________________________________________________________________
                    #                                             #    передаем ход игроку
                    # _____________________________________________________________________
    print(f"результат хода {res_txt}")
    await update.message.reply_text(res_txt)
    
    if hero_health > 0:
        await fight(update, context)
    else:
        await update.message.reply_text("Вы погибли... Начните новую игру")



async def next_enemy(update: Update, context):
    chat = update.effective_chat
    user = update.effective_user    


                                                           
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row

        current_game = conn.execute(
            "SELECT * FROM games WHERE chat_id = ? and user_id = ?", (chat.id, user.id)
        ).fetchone()
        hero = conn.execute(
            "SELECT * FROM hero WHERE id = ?", (current_game['hero_id'],)
            # "SELECT * FROM hero",
        ).fetchone()
        cur = conn.execute("SELECT * FROM enemies WHERE id = ?", (current_game["enemy_id"],))   
        enemy = cur.fetchone()

        pprint(dict(current_game))
        pprint(dict(hero))



        
        # hero["gold"] += enemy["gold"]
        new_level = hero["level"] + 1
       


        conn.execute(
            "UPDATE hero SET level = ?, gold = ? WHERE id = ?", (new_level, hero["gold"], hero["id"])
        )
        conn.commit()

        template_enemy = Game.ENEMIES[new_level]
        enemy = Enemy(
            template_enemy.name,
            template_enemy.health,
            template_enemy.damage_min,
            template_enemy.damage_max,
            template_enemy.crit_chance,
            template_enemy.miss_chance,
            template_enemy.exp,
            template_enemy.gold
        )

        pprint(dict(enemy))


        conn.execute("INSERT INTO Enemies (name, health, damage_min, damage_max, crit_chance, miss_chance, exp, gold) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",(enemy.name, enemy.health, enemy.damage_min, enemy.damage_max, enemy.crit_chance, enemy.miss_chance, enemy.exp, enemy.gold))

        enemy_id = cur.lastrowid

        conn.execute("UPDATE Games SET enemy_id = ? WHERE id = ?", (enemy_id, current_game["id"]))

        conn.commit()
        


    finally:
        conn.close()

    await fight(update, context)






async def attack(update: Update, context):
    chat = update.effective_chat
    user = update.effective_user    


                                                           
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row

        current_game = conn.execute(
            "SELECT * FROM games WHERE chat_id = ? and user_id = ?", (chat.id, user.id)
        ).fetchone()
        hero = conn.execute(
            "SELECT * FROM hero WHERE id = ?", (current_game['hero_id'],)
            # "SELECT * FROM hero",
        ).fetchone()
        cur = conn.execute("SELECT * FROM enemies WHERE id = ?", (current_game["enemy_id"],))   
        enemy = cur.fetchone()

        text = ""
        enemy_health = enemy["health"]

        is_miss = chance(enemy["miss_chance"])

        if chance(enemy["miss_chance"]):
            text+="Ты не попал по противнкиу"    
        else:
            krit_coef = 1
            if (chance(hero["crit_chance"])):
                krit_coef = random_crit()
                text  += "Критический удар"
            damage = int(hero["damage"]) * krit_coef
            enemy_health -= damage
            text += f"{hero["name"]} нанес {damage} урона\n"




        conn.execute(
            "UPDATE enemies SET health = ? WHERE id = ?", (enemy_health, enemy["id"])
        )
        conn.commit()
    finally:
        conn.close()



    await update.message.reply_text(text,)



    if enemy_health > 0:
        await enemy_turn(update, context)
    else:
        await update.message.reply_text("протиник повержен. Следующий противник...")
        await next_enemy(update, context)

async def fight(update: Update, context):
    chat = update.effective_chat
    user = update.effective_user


                                                           
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row

        current_game = conn.execute(
            "SELECT * FROM games WHERE chat_id = ? and user_id = ?", (chat.id, user.id)
        ).fetchone()
        hero = conn.execute(
            "SELECT * FROM hero WHERE id = ?", (current_game['hero_id'],)
            # "SELECT * FROM hero",
        ).fetchone()
        cur = conn.execute("SELECT * FROM Enemies WHERE id = ?", (current_game["enemy_id"],))

        enemy = cur.fetchone()
    finally:
        conn.close()
    res_text_enemy  = (
    f"Имя: {enemy['name']}\n"
    f"Здоровье: {enemy['health']}\n"
    "выбери действие: /attack /heal"
)



    await update.message.reply_text(res_text_enemy)



async def newgame(update: Update, context):
    chat = update.effective_chat
    user = update.effective_user




                                                             
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row                                               
        conn.execute(
            "DELETE FROM games WHERE chat_id = ? and user_id = ?",
            (chat.id, user.id),
        )
                                                # -------------------------------------
                                                #      чистим табл с играми и создаем новую
                                                # ---------------------------------------
        cur = conn.execute(
            "INSERT INTO games (user_id, chat_id) VALUES (?, ?)",
            (user.id, chat.id),
        )
        game_id = cur.lastrowid



        template_enemy = Game.ENEMIES[0]
        enemy = Enemy(
            template_enemy.name,
            template_enemy.health,
            template_enemy.damage_min,
            template_enemy.damage_max,
            template_enemy.crit_chance,
            template_enemy.miss_chance,
            template_enemy.exp,
            template_enemy.gold
        )


                                                # -------------------------------------------------------------
                                                #     # тут создаем противника 
                                                # ---------------------------------------------------------------




        enemy_index = 0
        conn.execute("INSERT INTO Enemies (name, health, damage_min, damage_max, crit_chance, miss_chance, exp, gold) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",(enemy.name, enemy.health, enemy.damage_min, enemy.damage_max, enemy.crit_chance, enemy.miss_chance, enemy.exp, enemy.gold))

        enemy_id = cur.lastrowid

        conn.execute("UPDATE Games SET enemy_id = ? WHERE id = ?", (enemy_id, game_id))

        conn.commit()


    # todo обнулить индекс и текущего противника

        conn.execute("UPDATE Games SET enemy_index = 0, enemy_id = NULL WHERE id = ?", (game_id,))
    finally:
        conn.close()

    heroes = "выберите персонажа"
    for i, hero in enumerate(Game.HEROES):
        heroes += f"\n{i} —  {hero.name}"


    chat = update.effective_chat
    user = update.effective_user
                                                                # -------------------------------------------------------------
                                                                # вывод информации о пользователе
                                                                # -------------------------------------------------------------
    await update.message.reply_text(f"""
Информация о чате:
ID: {chat.id}
Тип: {chat.type}
Название: {chat.title}
 
Информация о пользователе:
ID: {user.id}
Имя: {user.first_name}
Фамилия: {user.last_name}
Username: @{user.username}
Язык: {user.language_code}
""")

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

    chat = update.effective_chat
    user = update.effective_user


    player_id = int(update.message.text)
    template = Game.HEROES[player_id]
    hero = Hero(
        template.name,
        template.health,
        template.damage,
        template.crit_chance,
        template.miss_chance,
    )
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row 
        
        current_game = conn.execute("SELECT * FROM Games WHERE chat_id = ? AND user_id = ?", (chat.id, user.id)).fetchone()
        


        cur = conn.execute(
            "INSERT INTO hero (name, health, damage, crit_chance, miss_chance, level) VALUES (?, ?, ?, ?, ?, ?)",
            (hero.name, hero.health, hero.damage, hero.crit_chance, hero.miss_chance, hero.level),
        )
        new_hero_id = cur.lastrowid


        conn.execute("UPDATE Games SET hero_id = ? WHERE id = ?", (new_hero_id, current_game["id"]))

        conn.commit()
        print("успех")

    finally:
        conn.close()

    if current_game is None:
        await update.message.reply_text("Сначала начни игру /newgame")
        return
    else:
        res_text = (f"Вы выбрали персонажа: {hero.name}"
        f"его характеристики: /stats"
        f" текущая игра: {current_game["id"]}"
        )
        # hero.stats()
        await update.message.reply_text(res_text)




async def stats(update: Update, context):                           

    chat = update.effective_chat
    user = update.effective_user

                            # -------------------------------------------------------------
                            # вывод статистики
    try:                        # -------------------------------------------------------------
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row

        current_game = conn.execute(
            "SELECT * FROM games WHERE chat_id = ? and user_id = ? order by hero_id DESC limit 1", (chat.id, user.id)
        ).fetchone()
        
        
                                #  -------------------------------------------------   
                                #   достаем героя из дб
                                # --------------------------------------------------




        hero = conn.execute(
            "SELECT * FROM hero WHERE id = ?", (current_game['hero_id'],)
            # "SELECT * FROM hero",
        ).fetchone()



        pprint(dict(hero), sort_dicts=False)
        # pprint([dict(row) for row in hero], sort_dicts=False)

        print(len(hero))
    finally:
        conn.close()
    res_text1 = (
    f"айди героя: {hero['id']}\n"
    



    f"Имя: {hero['name']}\n"
    f"Здоровье: {hero['health']}\n"
    f"Урон: {hero['damage']}\n"
    f"Крит: {hero['crit_chance']}\n"
    f"Шанс промаха: {hero['miss_chance']}\n"
    "теперь в битву /fight"
)
    await update.message.reply_text(res_text1)


app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("game", game))
app.add_handler(CommandHandler("newgame", newgame))
app.add_handler(CommandHandler("stats", stats))
app.add_handler(CommandHandler("fight", fight))
app.add_handler(CommandHandler("attack", attack))
app.add_handler(CommandHandler("heal", heal))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

app.run_polling()





