from discord.ext import commands
from dragongear.dice.expressions import split_comment
from dragongear.dice.models import RollRequest
from ..formatting import render, send_text, send_fields


class Dice(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=['r'])
    async def roll(self, ctx, *, expression: str):
        """Roll an expression; append # followed by an optional comment."""
        expr, comment = split_comment(expression)
        result = await self.bot.work(self.bot.dice.roll, expr, comment)
        await send_text(ctx, render(result, self.bot.config.limits.output), self.bot.config.limits.output)

    @commands.command(aliases=['rrr'])
    async def iterroll(self, ctx, count: int, expression: str, difficulty: int = 0):
        """Repeat count times. Quote expressions containing spaces; DC is optional."""
        result = await self.bot.work(self.bot.dice.iterroll, expression, count, difficulty)
        summary = f'Total: {result.total}'
        if result.successes is not None:
            summary += f'; DC {result.difficulty}: {result.successes} successes'
        await send_text(ctx, summary, self.bot.config.limits.output)
        for item in result.results:
            await send_text(ctx, render(item, self.bot.config.limits.output), self.bot.config.limits.output)

    @commands.command(aliases=['multiroll', 'br', 'mr', 'batch'])
    async def batchroll(self, ctx, *tokens: str):
        """Alternate expression and quoted label; multiroll means batch, not iterative."""
        if not tokens or len(tokens) % 2 or len(tokens) > 50:
            raise ValueError('Supply 1–25 alternating expression and quoted label pairs.')
        requests = tuple(RollRequest(tokens[i], tokens[i+1]) for i in range(0, len(tokens), 2))
        results = await self.bot.work(self.bot.dice.batchroll, requests)
        await send_fields(ctx, 'Batch Roll Results', [(r.comment, render(r)) for r in results], self.bot.config.limits.output)

    @commands.command(hidden=True)
    async def seed(self, ctx, seed: int | None = None):
        """Reseed shared RNG. Explicit integer seeds require configured owner authorization."""
        authorized = self.bot.config.owner_id is not None and ctx.author.id == self.bot.config.owner_id
        await self.bot.work(lambda: self.bot.dice.reseed(seed, authorized=authorized))
        await send_text(ctx, 'Shared RNG reseeded. This does not improve odds.')

    @commands.command(aliases=['rc'])
    async def randchar(self, ctx, *, preset: str | None = None):
        """Generate attributes using a named preset (default DnD 5e)."""
        name, fallback, result = await self.bot.work(self.bot.dice.randchar, preset)
        title = name + (' (unknown preset; fell back to DnD 5e)' if fallback else '')
        await send_fields(ctx, title, [(f'Attribute {i}', render(r)) for i, r in enumerate(result.results, 1)], self.bot.config.limits.output)
