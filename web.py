
import os
import threading
import logging
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)

bot_thread = None
bot_running = False
bot_lock = threading.Lock()
bot_logs = []

def log(message):
    logging.info(message)
    bot_logs.append(message)
    if len(bot_logs) > 100:
        bot_logs.pop(0)

def bot_worker():
    global bot_running

    log("SIGMA GLORY BOT worker started")

    try:
        # Placeholder worker only.
        # Real bot engine is not connected yet.
        while bot_running:
            threading.Event().wait(2)

    except Exception as error:
        log(f"Worker error: {error}")

    finally:
        bot_running = False
        log("Worker stopped")

@app.route("/")
def dashboard():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
    <title>SIGMA GLORY BOT</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
    body {
        background:#080d18;
        color:#00ffff;
        font-family:Arial;
        text-align:center;
        padding:30px;
    }
    .card {
        max-width:420px;
        margin:40px auto;
        padding:25px;
        background:#111827;
        border-radius:15px;
    }
    button {
        padding:14px 25px;
        margin:8px;
        border:0;
        border-radius:8px;
        font-size:17px;
        cursor:pointer;
    }
    .start {background:#00cc77;color:white}
    .stop {background:#e63946;color:white}
    pre {
        background:#050505;
        color:#00ff99;
        padding:15px;
        text-align:left;
        overflow:auto;
    }
    </style>
    </head>
    <body>
    <div class="card">
    <h1>SIGMA GLORY BOT</h1>
    <h3 id="status">Checking...</h3>
    <button class="start" onclick="control('start')">START</button>
    <button class="stop" onclick="control('stop')">STOP</button>
    <h3>BOT LOGS</h3>
    <pre id="logs">Loading...</pre>
    </div>

    <script>
    async function control(action) {
        const response = await fetch('/' + action, {
            method:'POST'
        });
        const data = await response.json();
        alert(data.message);
        refresh();
    }

    async function refresh() {
        const response = await fetch('/status');
        const data = await response.json();

        document.getElementById('status').innerText =
            data.running ? '🟢 RUNNING' : '🔴 STOPPED';

        document.getElementById('logs').innerText =
            data.logs.join('\\n');
    }

    setInterval(refresh, 3000);
    refresh();
    </script>
    </body>
    </html>
    """)

@app.route("/start", methods=["POST"])
def start():
    global bot_thread, bot_running

    with bot_lock:
        if bot_running:
            return jsonify(message="Already running")

        bot_running = True
        bot_thread = threading.Thread(
            target=bot_worker,
            daemon=True
        )
        bot_thread.start()

    return jsonify(message="Worker started")

@app.route("/stop", methods=["POST"])
def stop():
    global bot_running

    with bot_lock:
        bot_running = False

    return jsonify(message="Stop requested")

@app.route("/status")
def status():
    return jsonify(
        running=bot_running,
        logs=bot_logs
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
    
