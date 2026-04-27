import sys
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

# Ensure backend can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.pubchem import get_query_smiles, get_3d_sdf
from backend.services.data_loader import load_dataset
from backend.services.recommender import recommend

app = Flask(__name__)
CORS(app) # Allow CORS for local testing

# Load the dataset globally when the function spins up
# Vercel preserves state between immediate consecutive invocations.
try:
    # Path is relative to the project root in Vercel
    df = load_dataset('backend/data/processed/drugs_final.csv')
except Exception as e:
    df = None
    print("Error loading dataset:", e)

@app.route('/api/recommend', methods=['POST'])
def get_recommendations():
    if df is None:
        return jsonify({"error": "Dataset could not be loaded."}), 500

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    condition = data.get('condition')
    allergy = data.get('allergy')

    if not condition or not allergy:
        return jsonify({"error": "Condition and allergy are required."}), 400

    # Fetch SMILES for the allergy
    query_smiles = get_query_smiles(allergy)
    if not query_smiles:
        return jsonify({"error": f"Could not find chemical structure for {allergy}."}), 404

    # Fetch SDF for the allergy
    allergy_sdf = get_3d_sdf(allergy, query_smiles)

    # Run the recommender
    results = recommend(query_smiles, condition, df)

    return jsonify({
        "allergy": allergy,
        "allergy_sdf": allergy_sdf,
        "condition": condition,
        "results": results
    })

# For local testing
if __name__ == '__main__':
    app.run(port=5000, debug=True)
