from discord.ext import commands
from ..formatting import render, send_fields, send_text


class Macros(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(aliases=['m'], invoke_without_command=True)
    async def macro(self, ctx):
        """Private macros: save, roll, list, stats, delete."""
        await send_text(ctx, 'Use macro save, roll, list, stats or delete.')

    @macro.command(name='save')
    async def save(self, ctx, name: str, *, expression: str):
        await self.bot.work(self.bot.store.save, ctx.author.id, name, expression)
        await send_text(ctx, 'Macro saved; use count reset to zero. Syntax is checked on execution.')

    @macro.command(name='roll')
    async def roll_macro(self, ctx, name: str):
        result, uses = await self.bot.work(self.bot.store.roll, ctx.author.id, name, self.bot.dice)
        await send_fields(ctx, 'Macro result', [(f'Use #{uses}: {name}', render(result))], self.bot.config.limits.output)

    async def show(self, ctx, stats):
        rows = await self.bot.work(self.bot.store.list, ctx.author.id, stats)
        if not rows:
            return await send_text(ctx, 'No macros saved.')
        await send_fields(ctx, 'Macro stats' if stats else 'Macros',
                          [(r.name, f'Uses: {r.uses}\n{r.expression}') for r in rows], self.bot.config.limits.output)

    @macro.command(name='list')
    async def list_macros(self, ctx):
        await self.show(ctx, False)

    @macro.command(name='stats')
    async def stats(self, ctx):
        await self.show(ctx, True)

    @macro.command(name='delete')
    async def delete(self, ctx, name: str):
        found = await self.bot.work(self.bot.store.delete, ctx.author.id, name)
        await send_text(ctx, 'Macro deleted.' if found else 'Macro not found.')
