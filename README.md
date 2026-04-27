# MedSwap: Intelligent Drug Alternative Recommender

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-Serverless-lightgrey.svg)](https://flask.palletsprojects.com/)
[![RDKit](https://img.shields.io/badge/Cheminformatics-RDKit-green.svg)](https://www.rdkit.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org)

## Overview
**MedSwap-AI** is a Clinical Decision Support Tool designed to help find safe and effective medication alternatives. When a user provides a **target condition** and a **known allergy**, the system filters out chemically similar allergens to prevent cross-reactivity, and ranks the safe alternatives based on clinical efficacy and patient sentiment.

### Disclaimer
*This project is for educational and technical proof-of-concept purposes only. It does not account for complex biological pathways or individual patient histories. It should not be used as medical advice. Always consult with a licensed physician.*

---

## Key Features
- **Allergen Cross-Reactivity Filtering:** Queries the **PubChem API** for molecular structures (SMILES) and uses **RDKit** to compute Morgan Fingerprints. It excludes alternative drugs that share a Tanimoto Similarity > 0.5 with the known allergen.
- **Sentiment-Driven Recommendation Engine:** Ranks safe alternatives using a custom composite score derived from clinical ratings and **NLTK VADER** NLP sentiment analysis of real patient reviews.
- **Interactive 3D Molecular Visualization:** Dynamically fetches 3D spatial coordinates (SDF) from PubChem (or programmatically embeds them via RDKit fallback) and renders auto-rotating, interactive 3D models directly in the browser using **3Dmol.js**.
- **Modern Glassmorphism UI:** A sleek, fully responsive Dark Mode frontend built with vanilla HTML/CSS/JS.
- **Serverless Ready:** Configured to deploy instantly on **Vercel** via Serverless Python Functions (`api/index.py`).

---

## Tech Stack
- **Backend Core:** Python, Pandas, RDKit (Cheminformatics), NLTK (NLP)
- **API Framework:** Flask, Vercel Serverless
- **External Data APIs:** PubChem PUG REST API
- **Frontend UI:** HTML5, CSS3 (Glassmorphism), Vanilla JavaScript, 3Dmol.js

---

## Project Structure

```text
MedSwapAI/
├── api/                     # Vercel Serverless entry points
│   └── index.py             # Flask app serving the /api/recommend endpoint
├── backend/
│   ├── data/
│   │   ├── processed/       # Curated drug/condition datasets
│   │   └── build_dataset.py # Pipeline to generate sentiment scores & extract data
│   ├── models/
│   │   └── similarity.py    # RDKit Tanimoto similarity math
│   ├── services/
│   │   ├── recommender.py   # Core filtering and ranking algorithm
│   │   ├── pubchem.py       # PubChem API integration (SMILES & 3D SDF)
│   │   └── data_loader.py   # Utilities to load CSVs
│   └── test_recommender.py  # Local testing script
├── frontend/                # Static assets for the user interface
│   ├── index.html           # Main UI and 3Dmol.js integration
│   ├── styles.css           # UI Styling (Dark mode, animations)
│   └── app.js               # Frontend logic and API integration
├── vercel.json              # Vercel routing configuration
└── requirements.txt         # Python dependencies for the backend
```

---

## How to Run Locally

### 1. Install Dependencies
Ensure you have Python installed, then install the required libraries:
```bash
pip install -r requirements.txt
```

### 2. Start the Backend API
Run the Flask server locally. This will expose the API on port 5000:
```bash
python api/index.py
```

### 3. Start the Frontend
In a new terminal window, navigate to the `frontend` folder and spin up a static server:
```bash
cd frontend
python -m http.server 8000
```

### 4. Test the Application
Open your browser and navigate to `http://localhost:8000`. 
Try testing the engine by entering **Target Condition:** `diabetes` and **Known Allergy:** `metformin`.

---

