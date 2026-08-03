# Daily Motivation Bot (Telegram)

Sends motivational quotes, affirmations, and success tips — on demand or on a daily schedule.

## Features
- `/quote` — random motivational quote right now
- `/affirmation` — random affirmation right now
- `/tip` — random success tip right now
- `/subscribe HH:MM` — get a combined quote + affirmation + tip message every day at that time (24h, UTC)
- `/unsubscribe` — stop daily messages
- `/status` — check your current subscription
- Subscriptions persist across restarts (stored in `subscribers.json`)

## 1. Create your bot
1. Open Telegram, message **@BotFather**.
2. Send `/newbot` and follow the prompts.
3. Copy the token it gives you (looks like `123456789:AAExampleTokenText`).

## 2. Install dependencies
```bash
pip install -r requirements.txt
```

## 3. Set your token
```bash
export BOT_TOKEN="your-token-here"
```
(On Windows: `set BOT_TOKEN=your-token-here`)

## 4. Run it
```bash
python bot.py
```
Open a chat with your bot on Telegram and send `/start`.

## Notes
- Daily times are interpreted in **UTC**. If you want a different timezone, adjust the hour in `/subscribe` accordingly, or edit `bot.py` to convert from a local timezone using the `zoneinfo` module.
- To keep the bot running continuously, deploy it on a small always-on server (e.g. a $5 VPS, Railway, Render, PythonAnywhere, or a Raspberry Pi) and run it with a process manager like `systemd`, `pm2`, or `tmux`/`screen`.
- To add more quotes, affirmations, or tips, just edit the lists in `content.py` — no other code changes needed.
- `subscribers.json` is created automatically the first time someone subscribes.

## Customization ideas
- Add `/random` combining all three categories (already used for the daily message — see `random_message()` in `bot.py`).
- Add categories (e.g. `/fitness`, `/business`) by adding new lists to `content.py` and new command handlers.
- Add inline buttons ("Another one!", "Share") using `telegram.InlineKeyboardMarkup`.
- Swap the daily UTC schedule for per-user timezones using Python's `zoneinfo`.
