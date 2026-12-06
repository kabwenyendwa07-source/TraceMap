from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/location", methods=["POST"])
def receive_location():
    data = request.get_json()

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    print("GPS Update:", latitude, longitude)

    return jsonify({"status": "received"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)