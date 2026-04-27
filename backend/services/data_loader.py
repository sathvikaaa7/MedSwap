import pandas as pd
from rdkit import Chem
from rdkit.Chem.rdFingerprintGenerator import GetMorganGenerator

generator = GetMorganGenerator(radius=2, fpSize=1024)

def smiles_to_fp(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return generator.GetFingerprint(mol)


def load_dataset(path):
    df = pd.read_csv(path)

    fps = []
    for sm in df["smiles"]:
        fp = smiles_to_fp(sm)
        fps.append(fp)

    df["fp"] = fps
    df = df[df["fp"].notnull()].reset_index(drop=True)

    return df