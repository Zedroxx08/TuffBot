import discord
from discord.ext import commands

# Rôles autorisés
ALLOWED_ROLES = [
    1449395452909846611,
    1449395539756974280
]

class Clear(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def has_allowed_role(self, member: discord.Member):
        return any(role.id in ALLOWED_ROLES for role in member.roles)

    @commands.command(name="clear")
    async def clear(self, ctx, amount: int = 100):
        # Vérifie les rôles
        if not self.has_allowed_role(ctx.author):
            return await ctx.send(
                "❌ Tu n'as pas la permission d'utiliser cette commande.",
                delete_after=5
            )

        # Limite de sécurité
        if amount < 1 or amount > 1000:
            return await ctx.send(
                "⚠️ Le nombre doit être entre 1 et 1000.",
                delete_after=5
            )

        await ctx.channel.purge(
            limit=amount,
            before=ctx.message
        )

        confirmation = await ctx.send(f"🧹 **{amount} messages supprimés.**")
        await confirmation.delete(delay=3)

async def setup(bot):
    await bot.add_cog(Clear(bot))