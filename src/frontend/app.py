from flask import Flask, render_template, jsonify, request, Response
import json
import time
import threading
import sys
from pathlib import Path


# Make src available for imports
SRC_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC_DIR))

import main

app = Flask(__name__)


# Start play application loop
threading.Thread(
    target=main.main, 
    daemon = True
).start()


@app.route("/")
def home():
        track = {
            "song_name": "Come Together",
            "album_name": "Abbey Road"
        }
        
        return render_template("index.html", track=track)


@app.route("/api/action", methods=["POST"])
def handle_action():
    data = request.get_json()

    action = data.get("action")

    if action:
         main.ACTION_QUEUE.put(action)

         return jsonify({"success": True})


@app.route("/api/events")
def stream_status():
    def generate():
        last_status = None

        while True:
            status = main.get_status()

            status_json = json.dumps(status)

            if status_json != last_status:
                yield f"data: {status_json}\n\n"
                last_status = status_json

            time.sleep(0.25)

    return Response(
        generate(),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

@app.route("/api/status")
def status():
    return jsonify({
        "status": "online",
        "player": "ready"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )