# OpenBotHost Deployment Checklist

## Before Upload
- [ ] Have your Discord bot TOKEN ready
- [ ] Have OpenBotHost account created
- [ ] Verify all files are in the project directory

## Files to Upload
- [ ] `bot.py` - Main bot file
- [ ] `db.py` - Database handler
- [ ] `steam.py` - API integration
- [ ] `requirements.txt` - Dependencies (v2 - clean version)
- [ ] `.env` - With your TOKEN (DO NOT commit to public repos!)
- [ ] `games_db.json` - Optional, for local game database
- [ ] `manage_games.py` - Optional, for local management

## On OpenBotHost Dashboard
- [ ] Create new bot or use existing
- [ ] Set **Main File** to: `bot.py`
- [ ] Add environment variable **TOKEN** with your Discord bot token
- [ ] Upload all files (or connect Git repository)
- [ ] Click **Install Dependencies** (should auto-run)
- [ ] Click **Start Bot**

## After Starting
- [ ] Check logs for errors
- [ ] Test bot with `/status` command in Discord
- [ ] Try `/review` command to create a test review
- [ ] Try `/reviews` to view all reviews

## Security Checklist
- [ ] `.env` file is in `.gitignore`
- [ ] TOKEN never exposed in code
- [ ] Git repository is private (if public, use .env with OpenBotHost secrets)
- [ ] API key security considered (currently hardcoded in steam.py)

## Troubleshooting
If bot won't start:
1. Check TOKEN in environment variables
2. Check Discord bot intents are enabled
3. Check OpenBotHost logs for error messages
4. Verify files are uploaded correctly

If commands don't work:
1. Run `/status` to check database connection
2. Check bot has slash command permissions in Discord server
3. Verify Message Content Intent is enabled if reading messages
