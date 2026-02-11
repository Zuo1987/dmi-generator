from flask import Flask, render_template, request, jsonify
from partsurfer_client import PartSurferClient
from extractor import extract_img_values

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/get_data", methods=["POST"])
def get_data():
    data = request.json
    queue = data.get("queue", [])

    if not queue:
        return jsonify({"error": "Keine Geräte übergeben"}), 400

    client = PartSurferClient()

    # EIN Token für gesamte Queue
    client.refresh_token()

    results = []
    raw_data = []

    for device in queue:
        serial = device["serial"]
        product = device["product"]

        try:
            api_response = client.search_with_existing_token(serial, product)
            extracted = extract_img_values(api_response)

            results.append({
                "serial": serial,
                "product": product,
                "extracted": extracted
            })

            raw_data.append({
                "serial": serial,
                "data": api_response
            })

        except Exception as e:
            results.append({
                "serial": serial,
                "product": product,
                "error": str(e)
            })

    return jsonify({
        "results": results,
        "raw": raw_data
    })


if __name__ == "__main__":
    app.run(debug=True)
