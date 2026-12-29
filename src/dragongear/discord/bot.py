import asyncio
from concurrent.futures import ThreadPoolExecutor
import logging
import sqlite3
import discord
from discord.ext import commands
from dragongear.dice.service import DiceService
from dragongear.storage.macros import MacroStore
from .formatting import send_text
from .cogs.dice import Dice
from .cogs.macros import Macros

logger = logging.getLogger(__name__)


class DragonGearBot(commands.Bot):
    def __init__(self, config):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix=config.prefix, intents=intents,
                         allowed_mentions=discord.AllowedMentions.none(), owner_id=config.owner_id)
        self.config = config
        self.dice = DiceService(config.limits)
        self.store = MacroStore(config.db_path)
        self.pool = None
        self.active_work = 0
        self.rates = commands.CooldownMapping.from_cooldown(5, 10, commands.BucketType.user)
        # Once per top-level invocation, not during help's command visibility
        # probes or again for macro subcommands.
        self.check_once(self.rate_check)

    async def rate_check(self, ctx):
        retry = self.rates.get_bucket(ctx.message).update_rate_limit()
        if retry:
            raise commands.CheckFailure('Rate limit: wait a few seconds.')
        return True

    async def setup_hook(self):
        self.pool = ThreadPoolExecutor(max_workers=self.config.limits.concurrency, thread_name_prefix='dragongear')
        await self.work(self.store.initialize)
        await self.add_cog(Dice(self))
        await self.add_cog(Macros(self))

    async def work(self, operation, *args):
        # Admission happens before submission, so executor queues cannot grow
        # without bound. Work stays accounted for even if a request is cancelled.
        if self.pool is None:
            raise RuntimeError('Bot has not started.')
        if self.active_work >= self.config.limits.concurrency:
            raise ValueError('Bot is busy; try again shortly.')
        self.active_work += 1
        loop = asyncio.get_running_loop()
        future = loop.run_in_executor(self.pool, operation, *args)
        future.add_done_callback(lambda _: setattr(self, 'active_work', self.active_work - 1))
        return await asyncio.shield(future)

    async def on_message(self, message):
        if not message.author.bot:
            await self.process_commands(message)

    async def on_command_error(self, ctx, error):
        error = getattr(error, 'original', error)
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, (ValueError, commands.CheckFailure)):
            text = str(error)
        elif isinstance(error, commands.UserInputError):
            text = 'Invalid arguments. See help for quoting and command syntax.'
        elif isinstance(error, (discord.HTTPException, sqlite3.Error)):
            text = 'Could not complete the request. Check bot permissions or try again later.'
        else:
            text = 'Could not complete the request.'
        # Log only exception types; library errors may contain raw user input.
        logger.warning('Command failed (%s)', type(error).__name__)
        try:
            await send_text(ctx, text)
        except discord.HTTPException:
            logger.warning('Could not deliver command error')

    async def close(self):
        await super().close()
        if self.pool is not None:
            self.pool.shutdown(wait=True)
            self.pool = None
