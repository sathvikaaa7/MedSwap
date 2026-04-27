from backend.models.similarity import similarity
from rdkit import Chem
from rdkit.Chem import AllChem

def smiles_to_fp(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol:
        return AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
    return None

def recommend(query_smiles, condition, df, top_k=5):
    query_fp = smiles_to_fp(query_smiles)

    if query_fp is None:
        return []

  
    condition_lower = condition.lower()
    condition_df = df[df['condition'].str.contains(condition_lower, na=False)]

    if condition_df.empty:
        return []

    results = []  
    for _, row in condition_df.iterrows():
       
        sim = similarity(query_fp, row["fp"])

        if sim > 0.5:
            continue

        norm_rating = row["rating"] / 10.0
    
        norm_sentiment = (row["sentiment"] + 1) / 2.0
       
        combined_score = (norm_rating * 0.5) + (norm_sentiment * 0.5)

        results.append({
            "drug": row["drug_name"],
            "smiles": row["smiles"],
            "similarity": round(sim, 2),
            "rating": round(row["rating"], 1),
            "sentiment": round(row["sentiment"], 2),
            "score": round(combined_score, 3),
            "fp": row["fp"]
        })


    results = sorted(results, key=lambda x: x['score'], reverse=True)

    # so we dont recommend same drug with different names
    final_results = []
    for res in results:
        is_duplicate = False
        for final_res in final_results:
            if similarity(res["fp"], final_res["fp"]) > 0.9:
                is_duplicate = True
                break
                
        if not is_duplicate:
            final_results.append({
                "drug": res["drug"],
                "smiles": res["smiles"],
                "similarity_to_allergen": res["similarity"],
                "rating": res["rating"],
                "sentiment": res["sentiment"],
                "score": res["score"],
                "fp": res["fp"]
            })
            
        if len(final_results) == top_k:
            break

    from backend.services.pubchem import get_3d_sdf

#output cleaning  
    final_output = []
    for r in final_results:
        final_output.append({
            "drug": r["drug"], 
            "score": r["score"], 
            "rating": r["rating"], 
            "sentiment": r["sentiment"], 
            "similarity_to_allergen": r["similarity_to_allergen"],
            "sdf": get_3d_sdf(r["drug"], r["smiles"])
        })
        
    return final_output