import discord
from discord.ext import commands
import config

class ReactionRoles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.message_id not in config.REACTION_ROLES:
            return

        if payload.guild_id != config.GUILD_ID:
            return

        guild = self.bot.get_guild(payload.guild_id)
        member = guild.get_member(payload.user_id)

        if member.bot:
            return

        emoji = str(payload.emoji)
        role_id = config.REACTION_ROLES[payload.message_id].get(emoji)
        role = guild.get_role(role_id)

        if role:
            await member.add_roles(role)

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload):
        if payload.message_id not in config.REACTION_ROLES:
            return

        if payload.guild_id != config.GUILD_ID:
            return

        guild = self.bot.get_guild(payload.guild_id)
        member = guild.get_member(payload.user_id)

        emoji = str(payload.emoji)
        role_id = config.REACTION_ROLES[payload.message_id].get(emoji)
        role = guild.get_role(role_id)

        if role:
            await member.remove_roles(role)

async def setup(bot):
    await bot.add_cog(ReactionRoles(bot))
