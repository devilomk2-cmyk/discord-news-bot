# Discord News Bot

A Discord bot that sends news messages to all server members via DM.

## Features

- `/news` - Send news message to all members
- `/stop` - Stop current news sending process
- `/test` - Test bot functionality
- `/owner` - Owner verification command
- `!ping` - Simple ping command

## Setup

1. Clone this repository
2. Install requirements: `pip install -r requirements.txt`
3. Set environment variable `BOT_TOKEN` with your Discord bot token
4. Run: `python main.py`

## Environment Variables

- `BOT_TOKEN` - Your Discord bot token

## Commands

- `/news <message>` - Send news to all members (Admin/Owner only)
- `/stop` - Stop news sending (Admin/Owner only)
- `/test` - Test bot (Everyone)
- `/owner` - Owner command (Owner only)
- `!ping` - Ping command (Everyone)
