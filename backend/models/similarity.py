from rdkit.DataStructs import TanimotoSimilarity

def similarity(fp1, fp2):
    if fp1 is None or fp2 is None:
        return 0.0
    return TanimotoSimilarity(fp1, fp2)
