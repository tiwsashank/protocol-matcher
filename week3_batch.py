# week3_batch.py — Batch match multiple patients against one trial
import pandas as pd
from week2_extractor import extract_eligibility_criteria
from week2_matcher import match_patient_to_trial
from week2_parser import get_patient_profile
import os

def batch_match(protocol_path, csv_path='data/breast_cancer_patients.csv', max_patients=50):
    # Extract criteria once — reuse for all patients
    print("Extracting eligibility criteria...")
    criteria = extract_eligibility_criteria(protocol_path)

    df = pd.read_csv(csv_path)
    results = []

    for i, row in df.head(max_patients).iterrows():
        patient_id = row['patient_id']
        print(f"Matching patient {i+1}/{min(max_patients, len(df))}: {patient_id}...")

        profile = get_patient_profile(patient_id, csv_path)
        match = match_patient_to_trial(profile, criteria)

        results.append({
            'patient_id': patient_id,
            'match_score': match['match_score'],
            'verdict': match['verdict'],
            'confidence': match['confidence'],
            'reasoning': match['reasoning']
        })

    # Sort by match score descending
    results_df = pd.DataFrame(results).sort_values('match_score', ascending=False)

    # Save to outputs folder
    os.makedirs('outputs', exist_ok=True)
    results_df.to_csv('outputs/batch_results.csv', index=False)
    print(f"Results saved to outputs/batch_results.csv")

    return results_df

if __name__ == "__main__":
    results = batch_match('protocols/Breast_cancer.json', max_patients=10)
    print(results)