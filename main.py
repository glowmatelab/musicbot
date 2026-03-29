import os
from pyrogram import Client, filters
from pytgcalls import PyTgCalls
from pytgcalls.types import AudioPiped
from yt_dlp import YoutubeDL

# Configuration from Environment Variables
API_ID = int(os.environ.get("API_ID"))
API_HASH = os.environ.get("API_HASH")
BOT_TOKEN = os.environ.get("BOT_TOKEN")
SESSION = os.environ.get("SESSION_STRING")

bot = Client("MusicBot", API_ID, API_HASH, bot_token=BOT_TOKEN)
assistant = Client("Assistant", API_ID, API_HASH, session_string=SESSION)
call_py = PyTgCalls(assistant)

queues = {}

def get_audio(query):
    ydl_opts = {"format": "bestaudio/best", "quiet": True}
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(f"ytsearch:{query}", download=False)['entries'][0]
        return info['url'], info['title']

@bot.on_message(filters.command("play") & filters.group)
async def play(client, message):
    chat_id = message.chat.id
    query = " ".join(message.command[1:])
    if not query:
        return await message.reply("Gaane ka naam toh likho, Manish bhai!")

    m = await message.reply("🔎 Searching...")
    try:
        link, title = get_audio(query)
        if chat_id not in queues:
            queues[chat_id] = []
            await call_py.join_group_call(chat_id, AudioPiped(link))
            await m.edit(f"▶️ **Playing:** {title}")
        else:
            queues[chat_id].append({"link": link, "title": title})
            await m.edit(f"📝 **Added to Queue:** {title}")
    except Exception as e:
        await m.edit(f"Error: {e}")

@bot.on_message(filters.command("stop") & filters.group)
async def stop(client, message):
    try:
        await call_py.leave_group_call(message.chat.id)
        queues.pop(message.chat.id, None)
        await message.reply("⏹ Stopped and Left VC.")
    except:
        await message.reply("Bot VC mein nahi hai!")

async def start_bot():
    await bot.start()
    await assistant.start()
    await call_py.start()
    print("Bot is Live on Tranger Cloud!")

import asyncio
loop = asyncio.get_event_loop()
loop.run_until_complete(start_bot())
loop.run_forever()