# week2_patient_parser.py — Load patient profile from CSV
import pandas as pd
import json

def get_patient_profile(patient_id, csv_path):
    df = pd.read_csv(csv_path)
    
    # Find patient by ID
    patient = df[df['patient_id'] == patient_id]
    
    if patient.empty:
        print(f"Patient {patient_id} not found!")
        return None
    
    # Convert to dictionary — AI reads this
    profile = patient.iloc[0].to_dict()
    # Replace NaN with "None" so AI can read it properly
    profile = {k: ("None" if pd.isna(v) else v) for k, v in profile.items()}
    # Remove manual verdict — AI should NOT see the answer
    profile.pop('manual_verdict', None)
    
    return profile

if __name__ == "__main__":
    print("=" * 50)
    print("PATIENT PROFILE TEST")
    print("=" * 50)
    profile = get_patient_profile('P001', 'data/breast_cancer_patients.csv')
    print(json.dumps(profile, indent=2))
    print("\nTotal patients in dataset:")
    df = pd.read_csv('data/breast_cancer_patients.csv')
    print(f"  {len(df)} patients")
    

# & c:\Projects\Project_2\venv\Scripts\python.exe week2_patient_parser.py