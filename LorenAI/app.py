from flask import Flask, render_template, request, jsonify
import requests
import json

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")

    try:
        # Anfrage an Ollama senden (Streaming aktivieren)
        with requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "gemma3:1b", "prompt": user_message},
            stream=True,
            timeout=120
        ) as response:

            if response.status_code != 200:
                return jsonify({"reply": f"LorenAI Fehler: HTTP {response.status_code}"})

            # Text aus Stream zusammensetzen
            full_reply = ""
            for line in response.iter_lines():
                if line:
                    data = json.loads(line.decode("utf-8"))
                    if "response" in data:
                        full_reply += data["response"]

            return jsonify({"reply": full_reply.strip()})

    except Exception as e:
        return jsonify({"reply": f"LorenAI Fehler: {e}"})

if __name__ == "__main__":
    app.run(debug=True)
