from flask import Flask, request, jsonify, render_template_string
from pymongo import MongoClient
import datetime

app = Flask(__name__)

# MongoDB connection
client     = MongoClient("localhost", 27017)
db         = client['C02_Meter']
collection_sgp30 = db['sgp30']

# POST: ESP32 sends data here
@app.route('/api/sgp30', methods=['POST'])
def write_sgp30_data():
    try:
        data = request.get_json()
        print(f"Received: {data}")

        data["timestamp"] = datetime.datetime.now().isoformat()

        result = collection_sgp30.insert_one(data)
        return jsonify({
            'message': 'Data saved.',
            'document_id': str(result.inserted_id),
            'timestamp': data["timestamp"]
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# GET: Last 20 readings for the chart
@app.route('/api/sgp30', methods=['GET'])
def get_sgp30_data():
    try:
        docs = list(
            collection_sgp30.find({}, {'_id': 0})
            .sort('timestamp', -1)
            .limit(20)
        )
        docs.reverse()  # oldest first so chart reads left to right
        if not docs:
            return jsonify({'message': 'No data found'}), 404
        return jsonify(docs), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# GET: Most recent single reading (for live number + gauge)
@app.route('/api/sgp30/latest', methods=['GET'])
def get_latest_sgp30():
    try:
        doc = collection_sgp30.find_one(
            {}, {'_id': 0},
            sort=[('timestamp', -1)]
        )
        if not doc:
            return jsonify({'message': 'No data found'}), 404
        return jsonify(doc), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# GET: Serve the dashboard page
import os

@app.route('/')
def dashboard():
    dir = os.path.dirname(__file__)
    return render_template_string(open(os.path.join(dir, 'dashboard.html')).read())

# Run
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)