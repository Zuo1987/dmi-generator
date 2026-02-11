from flask import Flask, render_template, request, jsonify
from extractor import extract_img_values
from partsurfer_client import PartSurferClient

app = Flask(__name__)
client = PartSurferClient()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get_data", methods=["POST"])
def get_data():
    data = request.get_json()
    lines = data.get("queue", [])

    if not lines:
        return jsonify({"error": "Keine Eingabedaten erhalten"}), 400

    # 🔐 Token EINMAL erneuern
    client._refresh_token()
    token = client._read_token()

    results = []
    raw_dump = []

    for idx, entry in enumerate(lines, start=1):
        serial = entry.get("serial")
        product = entry.get("product")

        if not serial or not product:
            results.append({
                "serial": serial,
                "product": product,
                "error": "Ungültige Eingabe"
            })
            continue

        try:
            raw = client.search_with_token(serial, product, token)
            extracted = extract_img_values(raw)

            results.append({
                "serial": serial,
                "product": product,
                "extracted": extracted
            })
            raw_dump.append(raw)

        except Exception as e:
            results.append({
                "serial": serial,
                "product": product,
                "error": str(e)
            })

    return jsonify({
        "results": results,
        "raw": raw_dump
    })

if __name__ == "__main__":
    app.run(debug=True)
