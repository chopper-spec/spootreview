# Vortexa Panel Setup - SpootReview Bot

## 📋 Files to Upload to Vortexa

Upload these files to your Vortexa server file manager:

```
bot.py                 (Main bot - 400KB)
db.py                  (Database - 2KB)
steam.py               (RAWG API - 5KB)
requirements.txt       (Dependencies - 1KB)
.env                   (Environment - copy from .env.example and add TOKEN)
games_db.json          (Optional - local game database)
```

## ⚙️ Vortexa Panel Configuration

### Step 1: Upload Files
- Go to **File Manager** in Vortexa panel
- Upload all files listed above to the root directory

### Step 2: Set Startup Command
In your Vortexa panel:
- **Startup Command** should be:
  ```
  python bot.py
  ```
  OR
  ```
  python3 bot.py
  ```

### Step 3: Environment Variables
In **Environment Variables** section, add:
```
TOKEN = your_discord_bot_token_here
```

(Copy your bot token from https://discord.com/developers/applications)

### Step 4: Install Dependencies
- Go to **Console** tab
- Run:
  ```
  pip install -r requirements.txt
  ```
- Wait for installation to complete

### Step 5: Start the Bot
- Click **Start Server** button
- Check console for:
  ```
  ✓ Logged in as SpootReview#5117
  ► Ready to receive reviews!
  ```

---

## 🔑 Getting Your Discord Bot Token

1. Go to https://discord.com/developers/applications
2. Click **New Application** → name it "SpootReview"
3. Go to **Bot** section → Click **Add Bot**
4. Under **TOKEN**, click **Copy** (this is your token)
5. Add it to `.env`: `TOKEN=paste_token_here`
6. Go to **OAuth2** → **URL Generator**
   - Scopes: `bot` + `applications.commands`
   - Permissions: `Send Messages`, `Embed Links`, `Manage Messages`
7. Copy generated URL and invite bot to your Discord server

---

## 🧪 Testing After Startup

Once bot is running in Vortexa:

1. Open your Discord server
2. Type `/status` - should show database is connected
3. Type `/review Elden Ring 9 Masterpiece score` - submit a test review
4. Type `/reviews` - see your test review
5. Check Vortexa **Console** for logs showing reviews being saved

---

## 📊 Database Persistence

- SQLite database (`games.db`) **auto-created** on first run
- Vortexa **persists files** between restarts ✓
- Reviews are **permanently saved**
- No additional setup needed!

---

## 🐛 If Something Goes Wrong

### Bot won't start?
Check Vortexa console for errors:
- Missing TOKEN? Add it in Environment Variables
- Python version issue? Use `python3 bot.py`
- Missing dependencies? Run `pip install -r requirements.txt`

### Commands don't work?
- Run `/status` to check database
- Verify bot has slash command permissions in Discord
- Check bot is in your Discord server

### Database errors?
- Vortexa maintains file persistence
- If corrupted, delete `games.db` and restart
- New database will auto-create on startup

---

## 📝 File Contents Quick Reference

### `.env` Template
```
TOKEN=your_discord_bot_token_here
```

### `requirements.txt`
```
discord.py==2.3.2
python-dotenv==1.0.0
requests==2.31.0
beautifulsoup4==4.12.2
```

---

## ✅ Complete Checklist

- [ ] Copy files locally (already done ✓)
- [ ] Get Discord bot token
- [ ] Create `.env` with TOKEN
- [ ] Upload all files to Vortexa File Manager
- [ ] Set Startup Command to `python bot.py`
- [ ] Add TOKEN environment variable
- [ ] Run `pip install -r requirements.txt` in console
- [ ] Click Start Server
- [ ] Test with `/status` command
- [ ] Create test review with `/review`

---

## 🎮 Bot Commands

Once running:
- `/review [game] [score] [review]` - Submit review
- `/reviews` - View all reviews  
- `/status` - Check bot health

Enjoy! 🚀
