import requests
from rdkit import Chem
from rdkit.Chem import AllChem

def get_smiles(drug):
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug}/property/CanonicalSMILES/JSON"
    try:
        res = requests.get(url)
        if res.status_code != 200:
            return None
        data = res.json()
        return data['PropertyTable']['Properties'][0]['ConnectivitySMILES']
    except:
        return None

def get_query_smiles(drug_name):
    return get_smiles(drug_name)

def generate_3d_from_smiles(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if not mol:
            return None
        mol = Chem.AddHs(mol)
        
        
        # 3d coordinates 
        res = AllChem.EmbedMolecule(mol, randomSeed=42)
        if res == -1: 
            return None
        AllChem.MMFFOptimizeMolecule(mol)
        mol = Chem.RemoveHs(mol)
        return Chem.MolToMolBlock(mol)
    except Exception as e:
        print("RDKit 3D generation error:", e)
        return None

def get_3d_sdf(drug_name, fallback_smiles=None):
    
    # fetching SDF from PubChem
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug_name}/SDF?record_type=3d"
    try:
        res = requests.get(url)
        if res.status_code == 200:
            return res.text
    except Exception:
        pass
   
    if fallback_smiles:
        return generate_3d_from_smiles(fallback_smiles)
    
    smiles = get_smiles(drug_name)
    if smiles:
        return generate_3d_from_smiles(smiles)
        
    return None