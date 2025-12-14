import discord
from discord.ext import commands

ROLE_EMOJI = {
    1449395452909846611: "👑",
    1449395539756974280: "🧠",
    1449395508123664537: "🛡️",
    1449395564478205972: "🔧",
    1449395593956036710: "🔥",
    1449395622435098657: "💯",
    1449395640776921229: "🟣",
    1449395660578099270: "👀",
    1449813227742691441: "🚫"
}

class NicknameModifier(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def clean_name(self, member: discord.Member) -> str:
        """
        Supprime emojis + décorations pour retrouver
        le VRAI pseudo serveur
        """
        name = member.display_name

        for emoji in ROLE_EMOJI.values():
            name = name.replace(emoji, "")

        name = (
            name.replace("「", "")
                .replace("」", "")
                .replace("✦", "")
                .strip()
        )

        return name

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):

        if before.roles == after.roles:
            return

        eligible_roles = [
            role for role in after.roles
            if role.id in ROLE_EMOJI
        ]

        base_name = self.clean_name(after)

        # 🔴 PLUS DE RÔLE → on enlève l’emoji mais garde le pseudo serveur
        if not eligible_roles:
            if after.display_name != base_name:
                try:
                    await after.edit(nick=base_name)
                except discord.Forbidden:
                    pass
            return

        # 🟢 rôle le plus haut
        best_role = max(eligible_roles, key=lambda r: r.position)
        emoji = ROLE_EMOJI[best_role.id]

        new_nick = f"{emoji}「✦{base_name}✦」"

        if after.display_name != new_nick:
            try:
                await after.edit(nick=new_nick)
            except discord.Forbidden:
                pass

async def setup(bot):
    await bot.add_cog(NicknameModifier(bot))
