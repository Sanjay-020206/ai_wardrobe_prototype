import os
import json
import uuid
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import requests
from clip_service import ClipService

load_dotenv()

BASE_DIR = os.path.dirname(__file__)
STATIC_DIR = os.path.join(BASE_DIR, "static", "default_wardrobe")
WARDROBE_JSON = os.path.join(BASE_DIR, "wardrobe.json")
ALLOWED_EXT = {"jpg", "jpeg", "png", "webp"}

os.makedirs(STATIC_DIR, exist_ok=True)

app = Flask(__name__, static_folder=None)
CORS(app)

if not os.path.exists(WARDROBE_JSON):
    with open(WARDROBE_JSON, "w", encoding="utf-8") as f:
        json.dump([], f, indent=2)

with open(WARDROBE_JSON, "r", encoding="utf-8") as f:
    try:
        wardrobe = json.load(f)
    except:
        wardrobe = []

clip = ClipService()

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@app.route("/api/wardrobe", methods=["GET"])
def get_wardrobe():
    host = request.host_url.rstrip("/")
    items = []
    for it in wardrobe:
        url = f"{host}/api/static/{it['file']}"
        items.append({**it, "url": url})
    return jsonify(items)


@app.route("/api/static/<path:fname>")
def serve_static(fname):
    return send_from_directory(STATIC_DIR, fname)


@app.route("/api/add_item", methods=["POST"])
def add_item():
    if "file" not in request.files:
        return jsonify({"error": "no file part"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "no selected file"}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "invalid file type"}), 400

    fname = secure_filename(file.filename)
    ext = fname.rsplit(".", 1)[1].lower()
    new_name = f"{uuid.uuid4().hex[:12]}.{ext}"
    save_path = os.path.join(STATIC_DIR, new_name)
    file.save(save_path)

    try:
        label_text = clip.classify(save_path)
    except Exception:
        label_text = "Unknown clothing"

    lower_label = label_text.lower()
    if any(w in lower_label for w in ["shirt", "t-shirt", "polo", "hoodie", "jacket", "blazer", "kurta", "sweatshirt"]):
        category = "top"
    else:
        category = "bottom"

    new_id = max([i["id"] for i in wardrobe], default=0) + 1
    new_item = {"id": new_id, "file": new_name, "label": label_text, "category": category}
    wardrobe.append(new_item)
    with open(WARDROBE_JSON, "w", encoding="utf-8") as f:
        json.dump(wardrobe, f, indent=2)

    host = request.host_url.rstrip("/")
    return jsonify({**new_item, "url": f"{host}/api/static/{new_name}"})


@app.route("/api/delete_item/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    item = next((i for i in wardrobe if i["id"] == item_id), None)
    if not item:
        return jsonify({"error": "item not found"}), 404
    path = os.path.join(STATIC_DIR, item["file"])
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass
    wardrobe.remove(item)
    with open(WARDROBE_JSON, "w", encoding="utf-8") as f:
        json.dump(wardrobe, f, indent=2)
    return jsonify({"success": True})


# ✅ WEATHER API
@app.route("/api/weather", methods=["GET"])
def get_weather():
    key = os.getenv("OPENWEATHER_API_KEY")
    lat = request.args.get("lat")
    lon = request.args.get("lon")

    if not lat or not lon:
        return jsonify({"error": "missing coordinates"}), 400

    if not key:
        # Fallback offline weather
        print("⚠️ No OPENWEATHER_API_KEY found — using fallback weather.")
        dummy_weather = {
            "main": {"temp": 27.5, "humidity": 60},
            "weather": [{"main": "Clear", "description": "clear sky"}],
            "name": "Offline Mode"
        }
        return jsonify(dummy_weather)

    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={key}"
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            return jsonify({"error": "Weather API request failed"}), r.status_code
        return jsonify(r.json())
    except Exception as e:
        print("Weather fetch failed:", e)
        dummy_weather = {
            "main": {"temp": 26.0, "humidity": 70},
            "weather": [{"main": "Clouds", "description": "scattered clouds"}],
            "name": "Fallback Weather"
        }
        return jsonify(dummy_weather)


# ✅ RECOMMENDATION AI
import random

@app.route("/api/recommend", methods=["POST"])
def recommend():
    data = request.get_json() or {}
    weather = data.get("weather", {})
    occasion = data.get("occasion", "casual").lower()

    try:
        temp = weather.get("main", {}).get("temp")
    except:
        temp = None

    tops = [i for i in wardrobe if i.get("category") == "top"]
    bottoms = [i for i in wardrobe if i.get("category") == "bottom"]

    if not tops or not bottoms:
        return jsonify({"error": "Wardrobe empty"}), 400

    def score_item(item):
        s = 0
        lab = item.get("label", "").lower()

        # 🌤 Temperature-based logic
        if temp is not None:
            if temp >= 28:
                if any(w in lab for w in ["t-shirt", "tee", "short", "linen", "cotton", "polo", "half sleeve"]):
                    s += 3
            elif temp <= 15:
                if any(w in lab for w in ["jacket", "sweat", "blazer", "wool", "long sleeve"]):
                    s += 3
            else:
                if any(w in lab for w in ["shirt", "jeans", "chino", "trouser"]):
                    s += 2

        # 👔 Occasion-based scoring
        if occasion == "formal":
            if any(w in lab for w in ["formal shirt", "blazer", "trouser", "chino", "collar", "suit"]):
                s += 4
            if any(w in lab for w in ["t-shirt", "short", "hoodie"]):
                s -= 3
        elif occasion == "casual":
            if any(w in lab for w in ["t-shirt", "polo", "jeans", "casual", "short", "denim"]):
                s += 3
        elif occasion == "party":
            if any(w in lab for w in ["black", "leather", "blazer", "jacket", "shine", "stylish"]):
                s += 4
            if "t-shirt" in lab:
                s -= 1

        # 💎 Style bonus (dark colors or trendy)
        if any(c in lab for c in ["black", "navy", "maroon", "red", "gray"]):
            s += 1

        return s

    # Rank all items
    top_sorted = sorted(tops, key=score_item, reverse=True)
    bottom_sorted = sorted(bottoms, key=score_item, reverse=True)

    # 🌀 Randomize — pick a random item from top 3 most suitable
    top_choice = random.choice(top_sorted[:min(3, len(top_sorted))]) if top_sorted else None
    bottom_choice = random.choice(bottom_sorted[:min(3, len(bottom_sorted))]) if bottom_sorted else None

    host = request.host_url.rstrip("/")
    def add_url(it):
        if not it:
            return None
        return {**it, "url": f"{host}/api/static/{it['file']}"}

    return jsonify({
        "top": add_url(top_choice),
        "bottom": add_url(bottom_choice)
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
