import pandas as pd
import requests
import time
import os
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

nltk.download('vader_lexicon', quiet=True)
sia = SentimentIntensityAnalyzer()

print("current working directory:", os.getcwd())

p1 = "raw/drugLibTest_raw.tsv"
p2 = "raw/drugLibTrain_raw.tsv"
train = pd.read_csv(p1, sep='\t')
test = pd.read_csv(p2, sep='\t')

df = pd.concat([train, test])

print("Total rows:", len(df))



df['text'] = df['commentsReview'].fillna('') + " " + df['benefitsReview'].fillna('')
df['sentiment'] = df['text'].apply(lambda x: sia.polarity_scores(x)['compound'])

df = df[['urlDrugName', 'condition', 'rating', 'sentiment']]

df['urlDrugName'] = df['urlDrugName'].str.strip().str.lower()
df['condition'] = df['condition'].str.strip().str.lower()


grouped = df.groupby(['urlDrugName', 'condition']).agg({
    'rating': 'mean',
    'sentiment': 'mean'
}).reset_index()



popular_conditions = ['acne', 'depression', 'anxiety', 'diabetes', 'type 2 diabetes', 'type 2 diabetes mellitus', 'hypertension', 'high blood pressure', 'infection']
grouped = grouped[grouped['condition'].isin(popular_conditions)]


grouped.to_csv('processed/drugs.csv', index=False)

def get_smiles(drug):
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug}/property/CanonicalSMILES/JSON"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return None
        data = response.json()
        return data['PropertyTable']['Properties'][0]['ConnectivitySMILES']
    except Exception as e:
        return None

data = []




#for unique drugs which arent in db
unique_drugs = grouped['urlDrugName'].unique()
smiles_dict = {}

print(f"Fetching SMILES for {len(unique_drugs)} unique drugs...")
for drug in unique_drugs:
    smiles = get_smiles(drug)
    smiles_dict[drug] = smiles
    print(f"{drug} -> {'OK' if smiles else 'Not found'}")
    time.sleep(0.2)

for i, row in grouped.iterrows():
    drug = row['urlDrugName']
    condition = row['condition']
    rating = row['rating']
    sentiment = row['sentiment']
    
    smiles = smiles_dict.get(drug)

    if smiles:
        data.append({
            'drug_name': drug,
            'condition': condition,
            'smiles': smiles,
            'rating': rating,
            'sentiment': sentiment
        })

final_df = pd.DataFrame(data)

final_df.to_csv('processed/drugs_final.csv', index=False)

print("Final dataset created with", len(final_df), "entries.")