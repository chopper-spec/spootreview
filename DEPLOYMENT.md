# SpootReview Bot - OpenBotHost Deployment Guide

## Quick Setup

### 1. **Upload Files to OpenBotHost**
Upload these files to your OpenBotHost workspace:
- `bot.py` (main bot file)
- `db.py` (database initialization)
- `steam.py` (RAWG API integration)
- `manage_games.py` (optional - local management tool)
- `games_db.json` (optional - local game database)
- `requirements.txt` (dependencies)
- `.env` (environment variables - see next step)

### 2. **Create Environment Variables (.env)**
Create a `.env` file with:
```
TOKEN=YOUR_DISCORD_BOT_TOKEN
```

**OR** use OpenBotHost's environment variable settings in the dashboard:
- Go to your bot settings
- Add environment variable: `TOKEN` = your Discord bot token

### 3. **Install Dependencies**
OpenBotHost will automatically install from `requirements.txt`

If not automatic, run:
```bash
pip install -r requirements.txt
```

### 4. **Set Main File**
In OpenBotHost dashboard:
- Set **Main File** to: `bot.py`

### 5. **Start the Bot**
Click "Start Bot" in the OpenBotHost dashboard

---

## File Structure

```
SpootReview/
├── bot.py              # Main Discord bot
├── db.py               # SQLite database handler
├── steam.py            # RAWG API integration
├── manage_games.py     # (Optional) Local game manager
├── games_db.json       # (Optional) Local game database
├── games.db            # SQLite database (auto-created)
├── requirements.txt    # Python dependencies
├── .env                # Environment variables
└── icon.png            # Bot icon (optional)
```

---

## Important Notes for Hosting

### Database (games.db)
- **SQLite is persistent** - your reviews will be saved
- Database file is created automatically in the bot's directory
- OpenBotHost maintains file persistence between restarts

### Environment Variables
- Never commit `.env` to Git
- Use `.gitignore` to exclude: `.env`, `__pycache__/`, `games.db`
- Store `TOKEN` in OpenBotHost's secure environment settings

### RAWG API
- API key is hardcoded in `steam.py`: `f80b4412059b4eddaf916a5884852074`
- Consider moving to `.env` for security:
```python
RAWG_API_KEY = os.getenv("RAWG_API_KEY", "f80b4412059b4eddaf916a5884852074")
```

### Discord Intents
- Bot requires **Message Content Privileged Intent** (optional but recommended)
- Go to Discord Developer Portal → Bot → Privileged Gateway Intents → Enable "Message Content Intent"

---

## Commands Available

### User Commands
- `/review` - Submit a game review with optional aspect ratings
- `/reviews` - View the last 10 reviews
- `/status` - Check bot and database status

### Admin Tools (Local)
- `python manage_games.py` - Manage local game database (run locally)

---

## Troubleshooting

### Bot won't start
- Check TOKEN is set correctly in OpenBotHost environment
- Verify Discord bot has necessary intents enabled
- Check logs in OpenBotHost dashboard

### Database errors
- SQLite file may need permissions - OpenBotHost handles this
- If needed, delete `games.db` to reset (will recreate on restart)

### API errors
- Check RAWG API key in `steam.py`
- Verify internet connection (OpenBotHost should have it)

---

## Optional Security Enhancement

Move API key to environment variable:

**In steam.py, replace:**
```python
RAWG_API_KEY = "f80b4412059b4eddaf916a5884852074"
```

**With:**
```python
RAWG_API_KEY = os.getenv("RAWG_API_KEY", "f80b4412059b4eddaf916a5884852074")
```

Then add `RAWG_API_KEY` to OpenBotHost environment variables.

---

## Support
- Discord.py docs: https://discordpy.readthedocs.io/
- OpenBotHost docs: Check their official guide
- RAWG API: https://rawg.io/apidocs
