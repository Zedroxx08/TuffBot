import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.reactions = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def setup_hook():
    await bot.load_extension("cogs.clear")
    await bot.load_extension("cogs.leveling")
    await bot.load_extension("cogs.logs")
    await bot.load_extension("cogs.nicknames")
    await bot.load_extension("cogs.reactions")
    await bot.load_extension("cogs.security")
    await bot.load_extension("cogs.welcome")

@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")
    print("All cogs loaded!")

bot.run(TOKEN)