import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from .config import Config


def main(argv=None):
    if argv and argv[0]=='characters':
        from .characters.admin import main as character_main
        raise SystemExit(character_main(argv[1:]))
    if argv:
        from .sheets.diagnostics import main as diagnostic_main
        raise SystemExit(diagnostic_main(argv))
    try:
        config = Config.from_env()
    except ValueError as error:
        raise SystemExit(str(error)) from None
    Path('logs').mkdir(exist_ok=True)
    handler = RotatingFileHandler('logs/dragongear.log', maxBytes=1_000_000, backupCount=3, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s'))
    logging.getLogger('dragongear').addHandler(handler)
    logging.getLogger('dragongear').setLevel(logging.INFO)
    from .discord.bot import DragonGearBot
    bot = DragonGearBot(config)
    try:
        bot.run(config.token, log_handler=None)
    except Exception:
        raise SystemExit('Bot startup failed. Check configuration, token, intents and connectivity.') from None
    finally:
        handler.close()


if __name__ == '__main__':
    import sys
    main(sys.argv[1:])
