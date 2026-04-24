from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from week2_extractor import extract_eligibility_criteria
from week2_parser import get_patient_profile
import json

load_dotenv()

def match_patient_to_trial(patient_profile, eligibility_criteria):
    llm = ChatOpenAI(model='gpt-4o', temperature=0)

    prompt = f"""You are an expert oncology clinical trial eligibility screener.

Evaluate if this patient meets the eligibility criteria for the clinical trial.

PATIENT PROFILE:
{json.dumps(patient_profile, indent=2)}

INCLUSION CRITERIA (patient must meet ALL):
{json.dumps(eligibility_criteria['inclusion_criteria'], indent=2)}

EXCLUSION CRITERIA (patient must meet NONE):
{json.dumps(eligibility_criteria['exclusion_criteria'], indent=2)}

AGE REQUIREMENT: {eligibility_criteria['min_age']} to {eligibility_criteria['max_age']}
SEX REQUIREMENT: {eligibility_criteria['sex']}

Return a JSON object with exactly these fields:
- match_score: number 0-100
- verdict: exactly one of ELIGIBLE / REVIEW NEEDED / NOT ELIGIBLE
- confidence: exactly one of HIGH / MEDIUM / LOW
- inclusion_met: list of inclusion criteria clearly met
- inclusion_failed: list of inclusion criteria not met
- inclusion_unknown: list of criteria that cannot be evaluated due to missing data
- exclusion_triggered: list of exclusion criteria triggered
- reasoning: 2-3 sentence clinical explanation of the verdict

Return ONLY valid JSON, no markdown, no backticks."""

    result = llm.invoke(prompt)
    content = result.content.strip()
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        raise ValueError(f"GPT returned invalid JSON:\n{content}")

if __name__ == "__main__":
    print("=" * 50)
    print("MATCHING PATIENT TO TRIAL")
    print("=" * 50)

    criteria = extract_eligibility_criteria('protocols/Breast_cancer.json')
    patient = get_patient_profile('P007', 'data/breast_cancer_patients.csv')

    print(f"\nPatient: P007")
    print(f"Trial: {criteria['trial_title']}")
    print("\nRunning AI match...")

    result = match_patient_to_trial(patient, criteria)

    print(f"\nMATCH SCORE: {result['match_score']}/100")
    print(f"VERDICT: {result['verdict']}")
    print(f"CONFIDENCE: {result['confidence']}")
    print(f"\nREASONING: {result['reasoning']}")
    print(f"\nINCLUSION MET ({len(result['inclusion_met'])}):")
    for c in result['inclusion_met']:
        print(f"  ✅ {c}")
    print(f"\nINCLUSION FAILED ({len(result['inclusion_failed'])}):")
    for c in result['inclusion_failed']:
        print(f"  ❌ {c}")
    print(f"\nUNKNOWN/MISSING DATA ({len(result['inclusion_unknown'])}):")
    for c in result['inclusion_unknown']:
        print(f"  ⚠️ {c}")
    if result['exclusion_triggered']:
        print(f"\nEXCLUSION TRIGGERED ({len(result['exclusion_triggered'])}):")
        for c in result['exclusion_triggered']:
            print(f"  🚫 {c}")
    else:
        print("\nNo exclusion criteria triggered ✅")