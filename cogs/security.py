import discord
from discord.ext import commands
import time
import config

class Security(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.joins = []

    @commands.Cog.listener()
    async def on_member_join(self, member):
        if member.guild.id != config.GUILD_ID:
            return

        now = time.time()
        self.joins.append(now)

        self.joins = [t for t in self.joins if now - t < config.RAID_TIME_WINDOW]

        # Vérification âge du compte
        account_age_days = (now - member.created_at.timestamp()) / 86400

        if account_age_days < config.MIN_ACCOUNT_AGE_DAYS:
            role = member.guild.get_role(config.QUARANTAINE_ROLE_ID)
            if role:
                await member.add_roles(role)

        # Anti-raid
        if len(self.joins) >= config.RAID_JOIN_LIMIT:
            role = member.guild.get_role(config.QUARANTAINE_ROLE_ID)
            if role:
                await member.add_roles(role)

            log = member.guild.get_channel(config.LOG_CHANNEL_ID)
            if log:
                await log.send("🚨 **ANTI-RAID ACTIVÉ** : trop de connexions rapides.")

async def setup(bot):
    await bot.add_cog(Security(bot))