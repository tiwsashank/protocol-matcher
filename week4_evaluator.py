# week5_evaluator.py — Measure matcher accuracy
import pandas as pd
from sklearn.metrics import precision_score, recall_score, confusion_matrix, classification_report
from week2_extractor import extract_eligibility_criteria
from week2_matcher import match_patient_to_trial
from week2_parser import get_patient_profile

def evaluate_matcher(protocol_path, ground_truth_path, csv_path):
    print("Extracting criteria...")
    criteria = extract_eligibility_criteria(protocol_path)

    ground_truth = pd.read_csv(ground_truth_path)
    ai_verdicts = []

    for _, row in ground_truth.iterrows():
        print(f"Evaluating {row['patient_id']}...")
        profile = get_patient_profile(row['patient_id'], csv_path)
        match = match_patient_to_trial(profile, criteria)
        ai_verdicts.append(match['verdict'])

    ground_truth['ai_verdict'] = ai_verdicts

    # Convert to binary: ELIGIBLE=1, everything else=0
    manual_binary = [1 if v == 'ELIGIBLE' else 0 for v in ground_truth['manual_verdict']]
    ai_binary = [1 if v == 'ELIGIBLE' else 0 for v in ground_truth['ai_verdict']]

    precision = precision_score(manual_binary, ai_binary)
    recall = recall_score(manual_binary, ai_binary)

    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    print(f"Precision: {precision:.1%}")
    print(f"Recall:    {recall:.1%}")
    print("\nConfusion Matrix:")
    print(confusion_matrix(manual_binary, ai_binary))
    print("\nFull Report:")
    print(classification_report(manual_binary, ai_binary, target_names=['Not Eligible', 'Eligible']))

    # Save comparison
    ground_truth.to_csv('test_data/evaluation_results.csv', index=False)
    print("\nDetailed results saved to test_data/evaluation_results.csv")

    return precision, recall

if __name__ == "__main__":
    evaluate_matcher(
        protocol_path='protocols/Breast_cancer.json',
        ground_truth_path='test_data/ground_truth.csv',
        csv_path='data/breast_cancer_patients.csv'
    )