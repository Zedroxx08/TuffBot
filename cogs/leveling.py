import discord
from discord.ext import commands, tasks
import sqlite3
import time
import math
import config

# ================== CONFIG ==================

XP_PER_MESSAGE = 10
XP_PER_REACTION = 5
XP_PER_MIN_VOICE = 2
XP_LOSS_PERCENT = 0.25

AFK_CHANNEL_ID = 1449394846308503655

RANK_ROLES = {
    5: 1449395640776921229,
    10: 1449395622435098657,
    20: 1449395593956036710,
}

# ================== COG ==================

class Leveling(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        # stocke le timestamp d'entrée en vocal (hors AFK)
        self.voice_times = {}

        # DB
        self.db = sqlite3.connect(
            "databases/levels.db",
            check_same_thread=False
        )
        self.cursor = self.db.cursor()
        self.setup_db()

        # tâche mensuelle
        self.monthly_xp_decay.start()

    # ================== DATABASE ==================

    def setup_db(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            xp INTEGER DEFAULT 0,
            level INTEGER DEFAULT 0
        )
        """)
        self.db.commit()

    def xp_to_level(self, xp):
        return int(math.sqrt(xp / 100))

    async def add_xp(self, member, amount):
        if amount <= 0:
            return

        self.cursor.execute("SELECT xp FROM users WHERE user_id=?", (member.id,))
        row = self.cursor.fetchone()

        if row is None:
            xp = amount
            level = self.xp_to_level(xp)
            self.cursor.execute(
                "INSERT INTO users (user_id, xp, level) VALUES (?, ?, ?)",
                (member.id, xp, level)
            )
        else:
            xp = row[0] + amount
            level = self.xp_to_level(xp)
            self.cursor.execute(
                "UPDATE users SET xp=?, level=? WHERE user_id=?",
                (xp, level, member.id)
            )

        self.db.commit()
        await self.update_rank(member, level)

    # ================== RANKS ==================

    async def update_rank(self, member, level):
        for lvl in sorted(RANK_ROLES):
            role = member.guild.get_role(RANK_ROLES[lvl])
            if not role:
                continue

            if level >= lvl and role not in member.roles:
                await member.add_roles(role)
            elif level < lvl and role in member.roles:
                await member.remove_roles(role)

    # ================== XP MESSAGE ==================

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

        await self.add_xp(message.author, XP_PER_MESSAGE)
        await self.bot.process_commands(message)

    # ================== XP RÉACTION ==================

    @commands.Cog.listener()
    async def on_reaction_add(self, reaction, user):
        if user.bot:
            return
        if reaction.message.author.id == user.id:
            return

        await self.add_xp(user, XP_PER_REACTION)

    # ================== XP VOCAL (AFK SAFE) ==================

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.bot:
            return

        now = time.time()

        # 🔵 Entrée en vocal (pas AFK)
        if not before.channel and after.channel:
            if after.channel.id != AFK_CHANNEL_ID:
                self.voice_times[member.id] = now
            return

        # 🟡 Passage NORMAL → AFK
        if before.channel and after.channel:
            if before.channel.id != AFK_CHANNEL_ID and after.channel.id == AFK_CHANNEL_ID:
                start = self.voice_times.pop(member.id, None)
                if start:
                    minutes = int((now - start) / 60)
                    await self.add_xp(member, minutes * XP_PER_MIN_VOICE)
            return

        # 🔴 Sortie du vocal
        if before.channel and not after.channel:
            start = self.voice_times.pop(member.id, None)
            if start:
                minutes = int((now - start) / 60)
                await self.add_xp(member, minutes * XP_PER_MIN_VOICE)

    # ================== PERTE XP MENSUELLE ==================

    @tasks.loop(hours=720)
    async def monthly_xp_decay(self):
        self.cursor.execute("SELECT user_id, xp FROM users")
        users = self.cursor.fetchall()

        guild = self.bot.get_guild(config.GUILD_ID)
        if not guild:
            return

        for user_id, xp in users:
            lost = int(xp * XP_LOSS_PERCENT)
            new_xp = max(0, xp - lost)
            new_level = self.xp_to_level(new_xp)

            self.cursor.execute(
                "UPDATE users SET xp=?, level=? WHERE user_id=?",
                (new_xp, new_level, user_id)
            )

            member = guild.get_member(user_id)
            if member:
                await self.update_rank(member, new_level)

        self.db.commit()


# ================== SETUP ==================

async def setup(bot):
    await bot.add_cog(Leveling(bot))