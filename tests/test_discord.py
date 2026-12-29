import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
import pytest
import discord
from discord.ext import commands
from dragongear.config import Config, Limits
from dragongear.discord.bot import DragonGearBot
from dragongear.discord.formatting import clip, explanation, render
from dragongear.dice.models import RollResult


async def context(bot, text, *, user=1, guild=None, is_bot=False):
    author = SimpleNamespace(id=user, bot=is_bot, display_name='Tester')
    channel = SimpleNamespace(id=10, send=AsyncMock())
    message = SimpleNamespace(content=bot.config.prefix+text, author=author,
        guild=guild, channel=channel, _state=bot._connection,
        created_at=datetime.now(timezone.utc), edited_at=None, attachments=[])
    ctx = await bot.get_context(message)
    ctx.send = AsyncMock()
    return ctx


def run(test, tmp_path, limits=Limits()):
    async def scenario():
        bot = DragonGearBot(Config('not-a-real-token','local!',tmp_path/'m.db',99,limits))
        async with bot:
            bot._connection.user = SimpleNamespace(id=999,display_name='DragonGearBot')
            await bot.setup_hook()
            await test(bot)
    asyncio.run(scenario())


def test_command_registry(tmp_path):
    async def check(bot):
        for name, aliases in {'roll':['r'],'iterroll':['rrr'],
                'batchroll':['multiroll','br','mr','batch'],'randchar':['rc'],'macro':['m']}.items():
            for alias in aliases: assert bot.get_command(alias) is bot.get_command(name)
        assert bot.get_command('seed').hidden
        assert bot.intents.message_content
        assert bot.allowed_mentions.to_dict() == {'parse': []}
        assert bot.get_command('help')
        assert set(c.name for c in bot.get_command('macro').commands) == {'save','roll','list','stats','delete'}
        assert {c.name for c in bot.commands} == {'help','roll','iterroll','batchroll','randchar','macro','seed'}
    run(check,tmp_path)


@pytest.mark.parametrize('guild',[None,SimpleNamespace(id=123)])
def test_parsing_and_output(tmp_path,guild):
    async def check(bot):
        for index, text in enumerate(['r 4/3 # adv # @everyone','rrr 2 "1 + 2" 3',
                'multiroll "1 + 1" "first label" 3 "second label"', 'rc DnD 5e Easy']):
            ctx = await context(bot,text,user=index+1,guild=guild)
            await ctx.command.invoke(ctx)
            assert ctx.send.await_count
            for call in ctx.send.call_args_list:
                assert call.kwargs['allowed_mentions'].to_dict() == {'parse': []}
                if 'embed' in call.kwargs:
                    e = call.kwargs['embed']
                    assert len(e) <= 6000 and len(e.fields) <= 25
                    assert all(len(f.value)<=1024 and len(f.name)<=256 for f in e.fields)
                else: assert len(call.args[0]) <=1800
        ctx = await context(bot,'roll 1 # @everyone <@123>')
        await ctx.command.invoke(ctx)
        assert '@everyone' in ctx.send.call_args.args[0]
    run(check,tmp_path)


@pytest.mark.parametrize('text',['batchroll 1 label 2','batchroll 1 ok 1/0 bad','iterroll 0 d6','iterroll two d6','seed 42','roll','batchroll'])
def test_command_errors_no_partial(tmp_path,text):
    async def check(bot):
        ctx = await context(bot,text)
        with pytest.raises(commands.CommandError) as raised:
            await ctx.command.invoke(ctx)
        assert not ctx.send.await_count
        await bot.on_command_error(ctx,raised.value)
        assert ctx.send.await_count == 1
        response = ctx.send.call_args.args[0]
        assert 'Traceback' not in response and bot.config.token not in response
    run(check,tmp_path)


def test_seed_permissions(tmp_path):
    async def check(bot):
        for text,user in [('seed',1),('seed 42',99)]:
            ctx = await context(bot,text,user=user)
            await ctx.command.invoke(ctx)
            assert '42' not in ctx.send.call_args.args[0]
    run(check,tmp_path)


def test_macro_commands(tmp_path):
    async def check(bot):
        # Distinct users for rate-limit accounting, with direct callbacks for
        # repeated macro operations; argument parsing is separately exercised.
        ctx = await context(bot,'macro save "test name" 1 + 2')
        await ctx.command.invoke(ctx)
        assert bot.store.list(1)[0].expression == '1 + 2'
        for name, args in [('roll',('test name',)),('list',()),('stats',()),('delete',('test name',))]:
            command = bot.get_command('macro '+name)
            await command.callback(command.cog,ctx,*args)
        assert not bot.store.list(1)
    run(check,tmp_path)


def test_send_failure_keeps_macro_count(tmp_path):
    async def check(bot):
        bot.store.save(1,'x','1')
        ctx = await context(bot,'macro roll x')
        error = discord.Forbidden(SimpleNamespace(status=403,reason='Forbidden'), 'denied')
        ctx.send.side_effect = error
        with pytest.raises(commands.CommandInvokeError): await ctx.command.invoke(ctx)
        assert bot.store.list(1)[0].uses == 1
        await bot.on_command_error(ctx,error)  # Second send failure is contained.
    run(check,tmp_path)


def test_ignore_bots_and_rate_limit(tmp_path):
    async def check(bot):
        bot.process_commands = AsyncMock()
        ctx = await context(bot,'roll 1',is_bot=True)
        await bot.on_message(ctx.message)
        bot.process_commands.assert_not_awaited()
        ctx.message.author.bot = False
        await bot.on_message(ctx.message)
        bot.process_commands.assert_awaited_once()
        for _ in range(5): assert await bot.rate_check(ctx)
        with pytest.raises(commands.CheckFailure): await bot.rate_check(ctx)
    run(check,tmp_path)


def test_bounded_concurrency(tmp_path):
    import threading
    async def check(bot):
        entered, release = threading.Event(),threading.Event()
        def busy():
            entered.set()
            assert release.wait(3)
        task = asyncio.create_task(bot.work(busy))
        while not entered.is_set(): await asyncio.sleep(.001)
        try:
            with pytest.raises(ValueError,match='busy'): await bot.work(lambda:None)
            task.cancel()
            with pytest.raises(asyncio.CancelledError): await task
            with pytest.raises(ValueError,match='busy'): await bot.work(lambda:None)
        finally: release.set()
        while bot.active_work: await asyncio.sleep(.001)
    run(check,tmp_path,Limits(concurrency=1))


def test_formatting():
    raw='[6,5,4 ~~ 1,1] * 2'
    assert explanation(raw) == '[6,5,4,~~1,1~~] × 2'
    result = RollResult('d6','d6',123.25,'x'*10000,'@everyone')
    text = render(result,100)
    assert text.startswith('Result: 123.25') and len(text)<=100 and '[truncated]' in text
    assert result.raw_explanation == 'x'*10000


def test_help(tmp_path):
    async def check(bot):
        ctx = await context(bot,'help')
        await ctx.command.invoke(ctx)
        sent = ctx.channel.send.call_args_list
        assert sent
        text = '\n'.join(c.args[0] for c in sent)
        assert 'batchroll' in text and 'seed' not in text
        assert all(len(c.args[0]) <= 2000 for c in sent)
    run(check,tmp_path)


def test_batch_25_long_explanations(tmp_path):
    async def check(bot):
        bot.dice.evaluator = lambda *args,**kwargs:(321,'x'*10000)
        text = 'batchroll ' + ' '.join('1 "'+str(i)+' '+('label'*45)+'"' for i in range(25))
        ctx = await context(bot,text)
        await ctx.command.invoke(ctx)
        assert ctx.send.await_count==25
        for call in ctx.send.call_args_list:
            embed = call.kwargs['embed']
            assert len(embed)<=6000
            assert embed.fields[0].value.startswith('Result: 321')
            assert '[truncated]' in embed.fields[0].value
            assert len(embed.fields[0].value)<=1024 and len(embed.fields[0].name)<=256
    run(check,tmp_path)


def test_top_level_rate_limit_and_help_probes(tmp_path):
    async def check(bot):
        bot.dispatch = Mock()
        for _ in range(5):
            ctx = await context(bot,'macro list')
            await bot.invoke(ctx)
            assert ctx.send.await_count == 1
        ctx = await context(bot,'macro list')
        await bot.invoke(ctx)
        assert not ctx.send.await_count
        errors = [c for c in bot.dispatch.call_args_list if c.args[0] == 'command_error']
        assert len(errors)==1 and isinstance(errors[0].args[2],commands.CheckFailure)
        ctx = await context(bot,'help',user=2)
        await bot.invoke(ctx)
        text = '\n'.join(c.args[0] for c in ctx.channel.send.call_args_list)
        assert all(name in text for name in ['roll','iterroll','batchroll','macro','randchar'])
    run(check,tmp_path)
