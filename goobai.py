import discord
from discord.ext import commands
import aiohttp
import json
import queue
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Bot token and config from environment variables
BOT_TOKEN = os.getenv('BOT_TOKEN')
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434/api/generate')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'mythomax-local')

# Set up Discord intents
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
client = discord.Client(intents=intents)

ROLE_ID = 1400899065364873320
TEXT_CHANNEL_ID = 1119185660276920350

@client.event
async def on_ready():
    print(f'GoobAI is online as {client.user}!')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    role_mentioned = any(role.id == ROLE_ID for role in message.role_mentions)
    bot_mentioned = client.user in message.mentions

    if not (bot_mentioned or role_mentioned):
        return

    if (bot_mentioned or role_mentioned) and "get in here..." in message.content.lower():
        if message.author.voice and message.author.voice.channel:
            try:
                await message.author.voice.channel.connect()
                await message.channel.send(f"ON MY WAY!")
            except discord.ClientException:
                await message.channel.send(f"I'm already here silly!")
            return
        else:
            await message.channel.send("MMM Could you join a voice channel first? I'm a bit nervous...")
            return

    prompt = message.content
    prompt = prompt.replace(f"<@{client.user.id}>", "")
    prompt = prompt.replace(f"<@&{ROLE_ID}>", "")
    prompt = prompt.strip()

    context = ""
    if message.reference:
        try:
            replied_message = await message.channel.fetch_message(message.reference.message_id)
            if replied_message:
                context = f"{message.author.display_name} is replying to: \"{replied_message.content}\" which was written by: {replied_message.author.display_name}\n"
        except Exception:
            pass

    if not prompt and not context:
        await message.channel.send("Yes?")
        return

    full_prompt = context + f"{message.author.display_name} says: \"{prompt}\""

    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": full_prompt,
                "stream": False
            }

            async with session.post(OLLAMA_URL, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    response = data.get("response", "SHUT UUUUUUUPPPP")
                    await message.channel.send(response)
                else:
                    await message.channel.send("AHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH")
    except Exception as e:
        print(f"Error during Ollama API call: {e}")
        await message.channel.send("HAHAHAHAHAHAAAAAAAAAAHAHAHAHAHAHAHAHAHAHA")

client.run(BOT_TOKEN)
