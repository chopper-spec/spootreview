# Replit Deployment Guide for SpootReview Bot

## Step 1: Create a Replit Account & Repl
1. Go to [replit.com](https://replit.com) and create an account (free)
2. Click **+ Create** → Select **Import from GitHub** 
   - OR Click **+ Create** → **Python** (if uploading manually)

## Step 2: Upload Your Files
If using GitHub import:
- Connect your GitHub repo and import it

If uploading manually:
1. Upload these files to Replit:
   - `bot.py`
   - `db.py`
   - `steam.py`
   - `requirements.txt`
   - `games_db.json`
   - `.replit` (included)
   - `keep_alive.py` (included - optional)

2. Create `.env` file in Replit:
   - Click **Files** → **Add file** → `.env`
   - Paste your Discord bot token:
     ```
     TOKEN=your_discord_bot_token_here
     ```

## Step 3: Install Dependencies
In the Replit console, run:
```bash
pip install -r requirements.txt
pip install flask  # optional, for keep_alive.py
```

## Step 4: Update bot.py (Optional - for 24/7 uptime)
At the top of your `bot.py`, add:
```python
# Add this after other imports, around line 7
try:
    from keep_alive import start_keep_alive
    start_keep_alive()
except ImportError:
    pass
```

## Step 5: Run the Bot
Click the **Run** button (or type `python bot.py` in console)

Expected output:
```
✓ Database initialized at: /home/runner/SpootReview/games.db
Logged in as YourBotName
```

## Step 6: Enable 24/7 Uptime (Optional but Recommended)
Replit free tier puts bots to sleep after 15 minutes of inactivity.

**Option A: Use Keep-Alive Server** (what I added)
- Already set up in your bot.py if you add the import
- Pings your bot to keep it alive

**Option B: GitHub Actions** (more reliable)
- Set up a cron job to ping your Replit every 5 minutes
- See section below

**Option C: Replit Always-On** 
- Requires paid Replit subscription ($7/month)

---

## GitHub Actions Setup (For Free 24/7 Uptime)

1. Go to your GitHub repo → **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
   - Name: `REPLIT_URL`
   - Value: Your Replit's public URL (find it when bot runs)

3. Create `.github/workflows/keep-alive.yml`:
```yaml
name: Keep Replit Alive

on:
  schedule:
    - cron: '*/5 * * * *'  # Every 5 minutes

jobs:
  keep-alive:
    runs-on: ubuntu-latest
    steps:
      - name: Ping Replit
        run: curl -f ${{ secrets.REPLIT_URL }} || true
```

4. Push to GitHub - GitHub Actions will ping your bot every 5 minutes

---

## Troubleshooting

### Bot doesn't start
- Check `.env` file has correct `TOKEN`
- Run `pip install -r requirements.txt` manually
- Check console for errors

### Bot goes offline after 15 minutes
- Use keep_alive.py OR GitHub Actions
- OR upgrade to Replit's paid Always-On

### Database errors
- SQLite files are stored in Replit's persistent storage
- `games.db` is created automatically on first run
- `games_db.json` should sync if uploaded

### "TOKEN not found" error
- Make sure `.env` file exists in root directory
- Verify variable name is exactly `TOKEN=...`

---

## Files Included
- `.replit` - Replit configuration (auto-runs bot.py)
- `keep_alive.py` - Optional Flask server to keep bot alive
- `REPLIT_SETUP.md` - This guide

## Next Steps
1. Deploy to Replit ✓
2. Test bot commands in Discord
3. Set up 24/7 uptime (GitHub Actions or keep_alive.py)
4. Done! Your bot is live 🚀
