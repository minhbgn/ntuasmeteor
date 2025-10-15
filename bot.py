import telebot
from flask import Flask, request, send_from_directory, jsonify
import os, json

TOKEN = "7790029630:AAGvRsq07lJdXBhmHqvv4dF7it0zBaa5ntM"  # replace with your bot token
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# Simple in-memory score database
scores = {}

@app.route("/")
def home():
    return "Bot is running!"

@app.route("/game.html")
def serve_game():
    return send_from_directory(".", "game.html")

@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
    update = telebot.types.Update.de_json(request.stream.read().decode("utf-8"))
    bot.process_new_updates([update])
    return "OK", 200

@bot.message_handler(commands=["start", "play"])
def send_game(message):
    bot.send_game(message.chat.id, "dodge_the_meteor")

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    # Open game when user clicks
    bot.answer_callback_query(call.id, url="https://ntuasmeteor.onrender.com/game.html")

@app.route("/score", methods=["POST"])
def save_score():
    data = request.json
    user_id = str(data.get("user_id", "unknown"))
    score = int(data.get("score", 0))
    scores[user_id] = max(scores.get(user_id, 0), score)
    return jsonify({"ok": True})

@bot.message_handler(commands=["leaderboard"])
def leaderboard(message):
    if not scores:
        bot.reply_to(message, "No scores yet! Play the game with /play 🚀")
        return
    top = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:5]
    text = "🏆 Top Players:\n"
    for i, (uid, sc) in enumerate(top, 1):
        text += f"{i}. {uid}: {sc}\n"
    bot.reply_to(message, text)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
