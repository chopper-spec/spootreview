import requests
from bs4 import BeautifulSoup
import json
import os

# RAWG API Key
RAWG_API_KEY = "f80b4412059b4eddaf916a5884852074"
RAWG_BASE_URL = "https://api.rawg.io/api"


def search_rawg_game(title):
    """Search for a game using RAWG API - comprehensive game database"""
    try:
        url = f"{RAWG_BASE_URL}/games"
        params = {
            "key": RAWG_API_KEY,
            "search": title,
            "page_size": 1
        }
        
        r = requests.get(url, params=params, timeout=5)
        data = r.json()
        
        if not data.get("results"):
            return None
        
        game = data["results"][0]
        
        # Extract platforms
        platforms = []
        if game.get("platforms"):
            platforms = [p["platform"]["name"] for p in game["platforms"]]
        
        platforms_str = ", ".join(platforms) if platforms else "Unknown"
        
        return {
            "name": game.get("name", title),
            "image": game.get("background_image"),
            "url": f"https://rawg.io/games/{game.get('slug')}",
            "platforms": platforms_str
        }
    except Exception as e:
        print(f"RAWG search error: {e}")
        return None


def search_local_database(title):
    """Search in local games database (JSON file)"""
    try:
        db_file = "games_db.json"
        
        if not os.path.exists(db_file):
            return None
        
        with open(db_file, "r", encoding="utf-8") as f:
            games_db = json.load(f)
        
        # Case-insensitive search
        title_lower = title.lower()
        for game in games_db:
            if title_lower in game.get("name", "").lower():
                return {
                    "name": game["name"],
                    "image": game.get("image"),
                    "url": game.get("url"),
                    "platforms": game.get("platforms", "Unknown")
                }
        
        return None
    except Exception as e:
        print(f"Local DB search error: {e}")
        return None


def search_game_smart(title):
    """
    Smart game search - tries multiple sources in order
    Uses RAWG API as primary source for comprehensive game data
    """
    sources = [
        search_local_database,  # Try local database first (fastest)
        search_rawg_game        # Try RAWG API (comprehensive database)
    ]
    
    for search_func in sources:
        result = search_func(title)
        if result:
            return result
    
    return None


def init_local_database():
    """Create a sample games database JSON file"""
    db_file = "games_db.json"
    
    if not os.path.exists(db_file):
        sample_games = [
            {
                "name": "The Legend of Zelda: Breath of the Wild",
                "image": "https://www.gstatic.com/culturalinstitute/datasets/aQZq-_LjmqSWJQ/0_0_500x500.jpg",
                "url": "https://www.nintendo.com/games/detail/the-legend-of-zelda-breath-of-the-wild-switch",
                "platforms": "Nintendo Switch"
            },
            {
                "name": "Elden Ring",
                "image": "https://eldenring.bandainamcoent.com/images/top/mainimg_pc.png",
                "url": "https://www.elden-ring.com",
                "platforms": "PC, PlayStation 5, Xbox Series X"
            }
        ]
        
        with open(db_file, "w", encoding="utf-8") as f:
            json.dump(sample_games, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Created games_db.json")
