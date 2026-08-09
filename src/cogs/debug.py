import datetime

import discord
from discord.ext import commands
from discord import app_commands

class DebugCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener("on_message")
    async def on_message_debug(self, message: discord.Message):
        if message.author.bot:
            return

        if str(message.author.id) != self.bot.OWNER_USER_ID:
            return

        if not self.bot.user:
            return

        if not message.content.startswith(self.bot.user.mention):
            return

        command = message.content.removeprefix(self.bot.user.mention).strip()
        commandData = command.split(" ")
        commandName = commandData[0]
        args = []
        if len(commandData) > 1:
            args = commandData[1:]

        if commandName == "reload":
            if len(args) == 0:
                await message.reply("引数がありません。")
                return
            await self.bot.reload_extension(args[0])
            await message.reply(f"✅Cogをリロードしました。\nCogパス: `{args[0]}`")
        elif commandName == "load":
            if len(args) == 0:
                await message.reply("引数がありません。")
                return
            await self.bot.load_extension(args[0])
            await message.reply(f"✅Cogをロードしました。\nCogパス: `{args[0]}`")
        else:
            await message.reply("❌コマンドが見つかりません。\n`reload` `load`")

async def setup(bot):
    await bot.add_cog(DebugCog(bot))