import re
import discord


def explanation(raw):
    return re.sub(r'\[([\d,]+) ~~ ([\d,]+)\]', r'[\1,~~\2~~]', raw).replace('*', '×')


def clip(text, limit):
    text = str(text)
    notice = ' … [truncated]'
    return text if len(text) <= limit else text[:max(0, limit-len(notice))] + notice[:limit]


def render(result, limit=1800):
    # Totals always precede verbose, user-controlled details.
    head = f'Result: {result.total}\n'
    details = f'{result.expanded_expression}\n{explanation(result.raw_explanation)}'
    if result.comment is not None:
        details += f'\nReason: {result.comment}'
    return head + clip(details, max(1, limit-len(head)))


async def send_text(ctx, text, limit=1800):
    # Split rather than omit entries/totals. No message deletion is needed.
    text = str(text)
    for start in range(0, max(1, len(text)), limit):
        await ctx.send(text[start:start+limit] or '(empty)', allowed_mentions=discord.AllowedMentions.none())


async def send_fields(ctx, title, fields, limit=1800):
    # One field per embed keeps both field and aggregate limits simple, even
    # for 25 long batch labels. Every total is retained.
    for name, value in fields:
        embed = discord.Embed(title=clip(title, 256))
        embed.add_field(name=clip(name, 256), value=clip(value, min(1024, limit)), inline=False)
        await ctx.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())
