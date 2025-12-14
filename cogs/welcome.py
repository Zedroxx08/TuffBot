import discord
from discord.ext import commands
import config

class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


    @commands.Cog.listener()
    async def on_member_join(self, member):
        if member.guild.id != config.GUILD_ID:
            return

        guild = member.guild
        channel = guild.get_channel(config.WELCOME_CHANNEL_ID)

        if channel:
            embed = discord.Embed(
                title="🟢 Nouveau membre",
                description=f"👋 {member.mention} est désormais **Tuff**.",
                color=discord.Color.green()
            )
            embed.set_footer(text=f"Membres : {guild.member_count}")
            embed.set_thumbnail(url=member.display_avatar.url)

            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        if member.guild.id != config.GUILD_ID:
            return

        guild = member.guild
        channel = guild.get_channel(config.WELCOME_CHANNEL_ID)

        if channel:
            embed = discord.Embed(
                title="🔴 Membre parti",
                description=f"❌ **{member.name}** n'est plus **Tuff**.",
                color=discord.Color.red()
            )
            embed.set_footer(text=f"Membres : {guild.member_count}")

            await channel.send(embed=embed)
async def setup(bot):
    await bot.add_cog(Welcome(bot))