# week2_extractor.py — Extract eligibility criteria from trial JSON
import json
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def extract_eligibility_criteria(json_path):
    # Load trial JSON
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    protocol = data['protocolSection']
    
    # Get basic trial info
    title = protocol['identificationModule']['briefTitle']
    elig_module = protocol['eligibilityModule']
    raw_criteria = elig_module.get('eligibilityCriteria', '')
    min_age = elig_module.get('minimumAge', 'Not specified')
    max_age = elig_module.get('maximumAge', 'Not specified')
    sex = elig_module.get('sex', 'ALL')
    
    print(f"Trial: {title}")
    print(f"Age: {min_age} - {max_age}")
    print(f"Sex: {sex}")
    print("Extracting criteria with AI...")
    
    # Use GPT-4o to structure the criteria
    llm = ChatOpenAI(model='gpt-4o', temperature=0)
    
    prompt = f"""Extract ALL eligibility criteria from this oncology clinical trial.
Return a JSON object with exactly these fields:
- trial_title: string
- inclusion_criteria: list of strings (each criterion as separate item)
- exclusion_criteria: list of strings (each criterion as separate item)
- min_age: string
- max_age: string
- sex: string

Raw criteria text:
{raw_criteria}

Min age: {min_age}
Max age: {max_age}
Sex requirement: {sex}

Return ONLY valid JSON, no markdown, no backticks."""

    result = llm.invoke(prompt)
    criteria = json.loads(result.content)
    return criteria

# ── TEST with Breast Cancer trial ──
if __name__ == "__main__":
    print("=" * 50)
    criteria = extract_eligibility_criteria('protocols/Breast_cancer.json')
    print(f"\nInclusion criteria found: {len(criteria['inclusion_criteria'])}")
    print(f"Exclusion criteria found: {len(criteria['exclusion_criteria'])}")
    print("\nINCLUSION CRITERIA:")
    for i, c in enumerate(criteria['inclusion_criteria'], 1):
        print(f"  {i}. {c}")
    print("\nEXCLUSION CRITERIA:")
    for i, c in enumerate(criteria['exclusion_criteria'], 1):
        print(f"  {i}. {c}")
        
#Run it:

# & c:\Projects\Project_2\venv\Scripts\python.exe week2_extractor.py