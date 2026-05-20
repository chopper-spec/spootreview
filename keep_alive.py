"""
Keep Alive server - pings the bot to prevent Replit from putting it to sleep
Optional but recommended for 24/7 uptime
"""

from flask import Flask
import threading

app = Flask(__name__)

@app.route('/')
def home():
    return 'Bot is alive!', 200

@app.route('/health')
def health():
    return {'status': 'ok'}, 200

def run_server():
    """Run Flask server on port 8080"""
    app.run(host='0.0.0.0', port=8080, debug=False)

def start_keep_alive():
    """Start keep-alive server in background thread"""
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
    print("✓ Keep-alive server started on port 8080")
