import discord
from discord.ext import commands

LOG_CHANNEL_ID = 1449395229546250260

class Logs(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def send_log(self, guild, embed):
        channel = guild.get_channel(LOG_CHANNEL_ID)
        if channel:
            await channel.send(embed=embed)

    # ─────────────── JOIN / LEAVE ───────────────
    @commands.Cog.listener()
    async def on_member_join(self, member):
        embed = discord.Embed(
            title="🟢 Membre rejoint",
            description=f"{member.mention}",
            color=discord.Color.green()
        )
        await self.send_log(member.guild, embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        # Vérifie si c'est un kick
        async for entry in member.guild.audit_logs(limit=1, action=discord.AuditLogAction.kick):
            if entry.target == member:
                embed = discord.Embed(
                    title="👢 Membre kick",
                    description=f"{member}\nPar: {entry.user}",
                    color=discord.Color.orange()
                )
                await self.send_log(member.guild, embed)
                return

        embed = discord.Embed(
            title="🔴 Membre parti",
            description=f"{member}",
            color=discord.Color.red()
        )
        await self.send_log(member.guild, embed)

    # ─────────────── ROLES ───────────────
    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if before.roles != after.roles:
            embed = discord.Embed(
                title="🔁 Rôles modifiés",
                description=f"{after.mention}",
                color=discord.Color.orange()
            )
            await self.send_log(after.guild, embed)

    # ─────────────── BAN / UNBAN ───────────────
    @commands.Cog.listener()
    async def on_member_ban(self, guild, user):
        embed = discord.Embed(
            title="⛔ Membre banni",
            description=f"{user}",
            color=discord.Color.dark_red()
        )
        await self.send_log(guild, embed)

    @commands.Cog.listener()
    async def on_member_unban(self, guild, user):
        embed = discord.Embed(
            title="♻️ Membre débanni",
            description=f"{user}",
            color=discord.Color.green()
        )
        await self.send_log(guild, embed)

    # ─────────────── VOICE (MUTE / DEAF) ───────────────
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        # Mute micro
        if before.mute != after.mute:
            embed = discord.Embed(
                title="🎙️ Micro modifié",
                description=f"{member.mention}\nMicro: {'Mute' if after.mute else 'Unmute'}",
                color=discord.Color.blue()
            )
            await self.send_log(member.guild, embed)

        # Casque
        if before.deaf != after.deaf:
            embed = discord.Embed(
                title="🎧 Casque modifié",
                description=f"{member.mention}\nCasque: {'Sourdine' if after.deaf else 'Actif'}",
                color=discord.Color.blue()
            )
            await self.send_log(member.guild, embed)

async def setup(bot):
    await bot.add_cog(Logs(bot))