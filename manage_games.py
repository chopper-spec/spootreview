"""
Simple tool to manage your local games database
Uses RAWG API for automatic game data detection
"""

import json
import os
import requests


DB_FILE = "games_db.json"
RAWG_API_KEY = "f80b4412059b4eddaf916a5884852074"
RAWG_BASE_URL = "https://api.rawg.io/api"


def get_game_data_from_rawg(title):
    """Get game data from RAWG API"""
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
        print(f"⚠ RAWG API error: {e}")
        return None


def load_games():
    """Load games from database"""
    if not os.path.exists(DB_FILE):
        return []
    
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_games(games):
    """Save games to database"""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(games, f, indent=2, ensure_ascii=False)
    print(f"◆ Saved {len(games)} games")


def add_game():
    """Add a new game to the database with smart RAWG data detection"""
    games = load_games()
    
    print("\n► Add a new game:")
    name = input("   Game name: ").strip()
    
    if not name:
        print("✗ Game name is required!")
        return
    
    # Check if game already exists
    name_lower = name.lower()
    existing_index = None
    for idx, game in enumerate(games):
        if name_lower == game.get("name", "").lower():
            existing_index = idx
            break
    
    if existing_index is not None:
        existing_game = games[existing_index]
        print(f"\n▲ Game '{existing_game['name']}' already exists in database!")
        print(f"   Platforms: {existing_game.get('platforms', 'Unknown')}")
        if existing_game.get('url'):
            print(f"   URL: {existing_game['url']}")
        print()
        
        print("┌─ What would you like to do? ─┐")
        print("│ ◈ [1] Edit this record       │")
        print("│ ◈ [2] Add as new entry       │")
        print("│ ◈ [3] Cancel                 │")
        print("└──────────────────────────────┘")
        
        choice = input("Choice (1-3): ").strip()
        
        if choice == "1":
            edit_game(existing_index)
            return
        elif choice == "2":
            pass  # Continue to add as new
        elif choice == "3":
            print("✗ Cancelled")
            return
        else:
            print("✗ Invalid choice")
            return
    
    # Smart game data detection from RAWG
    print(f"► Fetching game data from RAWG for '{name}'...")
    game_data = get_game_data_from_rawg(name)
    
    if game_data:
        print(f"◆ Found: {game_data['name']}")
        print(f"  Platforms: {game_data['platforms']}")
        if game_data['image']:
            print(f"  Image: {game_data['image'][:50]}...")
        
        use_data = input(f"Use this data? (y/n): ").strip().lower()
        if use_data == 'y':
            games.append(game_data)
            save_games(games)
            print(f"◆ Added '{game_data['name']}' to database")
            return
    
    print("▲ Could not auto-detect from RAWG")
    
    # Manual entry as fallback
    print("\n► Enter details manually:")
    image = input("   Image URL (optional): ").strip() or None
    url = input("   Game URL (optional): ").strip() or None
    platforms = input("   Platforms (e.g., 'PC, PlayStation 5'): ").strip() or "Unknown"
    
    games.append({
        "name": name,
        "image": image,
        "url": url,
        "platforms": platforms
    })
    
    save_games(games)
    print(f"◆ Added '{name}' to database")


def edit_game(index=None):
    """Edit an existing game record"""
    games = load_games()
    if index is None:
        list_games()
        try:
            index = int(input("Enter game number to edit: ")) - 1
            if not (0 <= index < len(games)):
                print("✗ Invalid number")
                return
        except ValueError:
            print("✗ Invalid input")
            return
    
    if not (0 <= index < len(games)):
        print("✗ Invalid index")
        return
    
    game = games[index]
    print(f"\n◈ Editing: {game['name']}")
    print(f"   Current platforms: {game.get('platforms', 'Unknown')}")
    
    # Try to get fresh data from RAWG
    print(f"► Fetching updated data from RAWG...")
    game_data = get_game_data_from_rawg(game['name'])
    
    if game_data:
        print(f"◆ Found updated data:")
        print(f"   Platforms: {game_data['platforms']}")
        
        use_new = input("Update with this data? (y/n): ").strip().lower()
        if use_new == 'y':
            games[index] = game_data
            save_games(games)
            print(f"◆ Updated '{game_data['name']}'")
            return
    
    # Manual edit
    print("\n► Edit fields (press Enter to keep current value):")
    new_name = input(f"   Name [{game['name']}]: ").strip() or game['name']
    new_image = input(f"   Image URL [{game.get('image', 'None')}]: ").strip() or game.get('image')
    new_url = input(f"   URL [{game.get('url', 'None')}]: ").strip() or game.get('url')
    new_platforms = input(f"   Platforms [{game.get('platforms', 'Unknown')}]: ").strip() or game.get('platforms')
    
    games[index] = {
        "name": new_name,
        "image": new_image,
        "url": new_url,
        "platforms": new_platforms
    }
    
    save_games(games)
    print(f"◆ Updated '{new_name}'")


def list_games():
    """Display all games in database"""
    games = load_games()
    
    if not games:
        print("◊ No games in database yet")
        return
    
    print(f"\n▌ Games in database ({len(games)} total):\n")
    for i, game in enumerate(games, 1):
        print(f"{i}. {game['name']}")
        if game.get('platforms'):
            print(f"   Platforms: {game['platforms']}")
        if game.get('url'):
            print(f"   URL: {game['url']}")
        print()


def remove_game():
    """Remove a game from the database"""
    games = load_games()
    
    if not games:
        print("◊ No games to remove")
        return
    
    list_games()
    
    try:
        index = int(input("Enter game number to remove: ")) - 1
        if 0 <= index < len(games):
            removed = games.pop(index)
            save_games(games)
            print(f"◆ Removed '{removed['name']}'")
        else:
            print("✗ Invalid number")
    except ValueError:
        print("✗ Invalid input")


def main():
    """Interactive menu"""
    while True:
        print("\n" + "╔" + "═"*40 + "╗")
        print("║      ▌ Games Database Manager        ║")
        print("╠" + "═"*40 + "╣")
        print("║ ◈ [1] List all games                ║")
        print("║ ◈ [2] Add a game                    ║")
        print("║ ◈ [3] Edit a game                   ║")
        print("║ ◈ [4] Remove a game                 ║")
        print("║ ◈ [5] Exit                          ║")
        print("╚" + "═"*40 + "╝")
        
        choice = input("Choose an option (1-5): ").strip()
        
        if choice == "1":
            list_games()
        elif choice == "2":
            add_game()
        elif choice == "3":
            edit_game()
        elif choice == "4":
            remove_game()
        elif choice == "5":
            print("◄ Goodbye!")
            break
        else:
            print("✗ Invalid choice")


if __name__ == "__main__":
    main()
