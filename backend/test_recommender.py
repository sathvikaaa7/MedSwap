from backend.services.pubchem import get_query_smiles
from backend.services.data_loader import load_dataset
from backend.services.recommender import recommend

df = load_dataset('backend/data/processed/drugs_final.csv')

query = "tetracycline"  
condition = "acne"  

smiles = get_query_smiles(query)

if smiles is None:
    print(f"Could not find SMILES for {query}")
else:
    result = recommend(smiles, condition, df)
    print(f"Recommendations for condition '{condition}', safe for allergy '{query}':\n")
    for r in result:
        print(f"{r['drug']} - Score: {r['score']:.2f} (Rating: {r['rating']}, Sentiment: {r['sentiment']:.2f}, Similarity to Allergen: {r['similarity_to_allergen']:.2f})")