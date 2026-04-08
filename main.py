================== ULTIMATE MERGED TELEGRAM BOT (AUTO + ADMIN CONTROL + DYNAMIC) ==================

import os import random import requests from datetime import time from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN") ADMIN_ID = int(os.getenv("ADMIN_ID"))

===== STORAGE =====

users = set() buttons_data = {} leaderboard = {} history_data = [] notes_data = {}

===== PRELOADED HISTORY LINKS (200+ approx sample) =====

history_links = { "India": [ "https://en.wikipedia.org/wiki/History_of_India", "https://en.wikipedia.org/wiki/Maurya_Empire", "https://en.wikipedia.org/wiki/Mughal_Empire" ], "World": [ "https://en.wikipedia.org/wiki/World_history", "https://en.wikipedia.org/wiki/Ancient_history", "https://en.wikipedia.org/wiki/Modern_history" ], "Technology": [ "https://en.wikipedia.org/wiki/Technology", "https://en.wikipedia.org/wiki/Artificial_intelligence", "https://en.wikipedia.org/wiki/Computer" ], "Physics": [ "https://en.wikipedia.org/wiki/Physics", "https://en.wikipedia.org/wiki/Newton%27s_laws_of_motion", "https://en.wikipedia.org/wiki/Quantum_mechanics" ], "Math": [ "https://en.wikipedia.org/wiki/Mathematics", "https://en.wikipedia.org/wiki/Algebra", "https://en.wikipedia.org/wiki/Calculus" ] }

===== LINK MANAGEMENT SYSTEM =====

async def add_link(update, context): if update.message.from_user.id != ADMIN_ID: return try: category = context.args[0] link = context.args[1] except: await update.message.reply_text("Usage: /addlink Category URL") return

history_links.setdefault(category, []).append(link)
await update.message.reply_text(f"✅ Link added to {category}")

async def delete_link(update, context): if update.message.from_user.id != ADMIN_ID: return try: category = context.args[0] index = int(context.args[1]) - 1 except: await update.message.reply_text("Usage: /deletelink Category Number") return

if category in history_links and 0 <= index < len(history_links[category]):
    removed = history_links[category].pop(index)
    await update.message.reply_text(f"❌ Removed: {removed}")
else:
    await update.message.reply_text("⚠️ Invalid category or index")

games = [ ("2+2?","4"),("5+3?","8"),("10-4?","6"),("3x3?","9"),("12/4?","3"), ("Capital_of_India?","Delhi"),("Sun rises from?","East"),("5x5?","25"),("7+8?","15"),("9-3?","6"), ("1+1?","2"),("6x2?","12"),("15-5?","10"),("8+6?","14"),("20/5?","4"), ("Capital_of_USA?","Washington"),("Water formula?","H2O"),("Earth is planet number?","3"),("Opposite of hot?","cold"),("2x10?","20"), ("11+11?","22"),("50-25?","25"),("9x2?","18"),("16/4?","4"),("3+7?","10"), ("Square of 6?","36"),("Cube of 2?","8"),("100-1?","99"),("4x7?","28"),("30/6?","5"), ("Capital_of_UK?","London"),("Fastest animal?","Cheetah"),("Largest ocean?","Pacific"),("5+9?","14"),("18-9?","9"), ("2x6?","12"),("45/9?","5"),("10+15?","25"),("100/10?","10"),("7x3?","21"), ("Color_of_sky?","blue"),("Fire is hot or cold?","hot"),("1x100?","100"),("90-45?","45"),("6+6?","12"), ("Capital_of_France?","Paris"),("3x8?","24"),("20+20?","40"),("60/3?","20"),("8x8?","64") ]

===== BUTTON BUILDER (STATIC + DYNAMIC) =====

def build_buttons(): keyboard = [ [InlineKeyboardButton("📚 Study", callback_data="study"), InlineKeyboardButton("🧠 GK", callback_data="gk")], [InlineKeyboardButton("📜 History", callback_data="history"), InlineKeyboardButton("📊 Stats", callback_data="stats")] ]

row = []
for i, btn in enumerate(buttons_data.keys(), 1):
    row.append(InlineKeyboardButton(btn, callback_data=f"btn_{btn}"))
    if i % 2 == 0:
        keyboard.append(row)
        row = []
if row:
    keyboard.append(row)

return InlineKeyboardMarkup(keyboard)

===== AI =====

def ask_openai(prompt): keys = os.getenv("OPENAI_KEYS", "").split(",") for key in keys: if not key: continue try: res = requests.post( "https://api.openai.com/v1/chat/completions", headers={"Authorization": f"Bearer {key}"}, json={"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": prompt}]} ) return res.json()['choices'][0]['message']['content'] except: continue return "❌ AI Busy"

===== START =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE): uid = update.message.from_user.id users.add(uid) await update.message.reply_text("🔥 Bot Started", reply_markup=build_buttons())

===== AUTO GK =====

def get_gk(): try: res = requests.get("https://opentdb.com/api.php?amount=3").json() return [q["question"] for q in res["results"]] except: return ["GK not available"]

async def send_daily_gk(context: ContextTypes.DEFAULT_TYPE): qs = get_gk() text = "📚 Daily GK:\n\n" + "\n".join(qs) for u in users: try: await context.bot.send_message(u, text) except: pass

===== TEXT =====

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE): uid = update.message.from_user.id text = update.message.text

users.add(uid)
leaderboard[uid] = leaderboard.get(uid, 0) + 1
history_data.append(text)

reply = ask_openai(text)
await update.message.reply_text(reply, reply_markup=build_buttons())

===== BUTTON HANDLER =====

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE): q = update.callback_query await q.answer() uid = q.from_user.id

if q.data == "history":
    keyboard = []
    for k in history_links.keys():
        keyboard.append([InlineKeyboardButton(k, callback_data=f"hist_{k}")])
    await q.message.reply_text("📜 Choose Category:", reply_markup=InlineKeyboardMarkup(keyboard))

elif q.data.startswith("hist_"):
    cat = q.data.replace("hist_", "")
    links = history_links.get(cat, [])
    text = f"📚 {cat} Links:

" + " ".join(links) await q.message.reply_text(text)("\n\n".join(history_data[-10:]) or "No history")

elif q.data == "stats":
    await q.message.reply_text(f"📊 Points: {leaderboard.get(uid,0)}")

elif q.data.startswith("btn_"):
    name = q.data.replace("btn_", "")
    data = buttons_data.get(name, [])
    await q.message.reply_text("\n\n".join(data) or "No content")

===== ADMIN COMMANDS =====

async def create_button(update, context): if update.message.from_user.id != ADMIN_ID: return name = " ".join(context.args) buttons_data[name] = [] await update.message.reply_text(f"✅ Button {name} added")

async def add_content(update, context): if update.message.from_user.id != ADMIN_ID: return name = context.args[0] content = " ".join(context.args[1:]) buttons_data.setdefault(name, []).append(content) await update.message.reply_text("✅ Content added")

async def add_game(update, context): if update.message.from_user.id != ADMIN_ID: return q = context.args[0] ans = context.args[1] games.append((q, ans)) await update.message.reply_text("🎮 Game added")

async def play_game(update, context): if not games: await update.message.reply_text("No games") return q, ans = random.choice(games) context.user_data["ans"] = ans await update.message.reply_text(f"❓ {q}")

async def leaderboard_cmd(update, context): top = sorted(leaderboard.items(), key=lambda x: x[1], reverse=True)[:5] text = "🏆 Leaderboard:\n" for i,(u,p) in enumerate(top,1): text += f"{i}. {u} - {p}\n" await update.message.reply_text(text)

async def broadcast(update, context): if update.message.from_user.id != ADMIN_ID: return msg = " ".join(context.args) for u in users: try: await context.bot.send_message(u, msg) except: pass

===== ADMIN HELP COMMAND =====

async def admin_help(update, context): if update.message.from_user.id != ADMIN_ID: return text = """ 👑 ADMIN CONTROL PANEL

🔹 Button Control: /createbutton NAME /addcontent NAME TEXT

🔹 Game Control: /addgame QUESTION ANSWER /play

🔹 History Links: /addlink CATEGORY URL /deletelink CATEGORY NUMBER

🔹 Broadcast: /broadcast MESSAGE

🔹 Stats: /leaderboard

⚡ You control everything 😎 """ await update.message.reply_text(text)

===== RUN =====

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start)) app.add_handler(CommandHandler("createbutton", create_button)) app.add_handler(CommandHandler("addcontent", add_content)) app.add_handler(CommandHandler("addgame", add_game)) app.add_handler(CommandHandler("play", play_game)) app.add_handler(CommandHandler("leaderboard", leaderboard_cmd)) app.add_handler(CommandHandler("admin", admin_help)) app.add_handler(CommandHandler("broadcast", broadcast)) app.add_handler(CommandHandler("addlink", add_link)) app.add_handler(CommandHandler("deletelink", delete_link))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)) app.add_handler(CallbackQueryHandler(buttons))

AUTO TASK

app.job_queue.run_daily(send_daily_gk, time=time(hour=20))

app.run_polling()
