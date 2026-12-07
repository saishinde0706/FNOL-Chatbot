import json
import os
from datetime import datetime


CLAIMS_FOLDER = "claims"


#next claim id, like CLM100001
def generate_claim_id():
    os.makedirs(CLAIMS_FOLDER, exist_ok=True)
    numbers = []

    for name in os.listdir(CLAIMS_FOLDER):
        number = name[3:-5]
        if name.startswith("CLM") and name.endswith(".json") and number.isdigit():
            numbers.append(int(number))

    return f"CLM{max(numbers, default=100000) + 1}"


#put the collected answers into the standard claim record
def build_claim(policy_number, values):
    return {
        "claim_id": generate_claim_id(),
        "policy_number": policy_number,
        "incident": {
            "date": values["incident_date"],
            "time": values.get("incident_time", ""),
            "type": values["incident_type"],
            "description": values["description"],
            "location": values["location"],
        },
        "claimant": {
            "phone": values["phone"],
            "email": values["email"],
        },
        "additional": {
            "police_report_filed": values["police_report"],
            "injuries": values["injuries"],
            "third_party_involved": values["third_party"],
        },
        "status": "FNOL_SUBMITTED",
        "submitted_at": datetime.now().isoformat(timespec="seconds"),
    }


def save_claim(claim):
    os.makedirs(CLAIMS_FOLDER, exist_ok=True)

    with open(os.path.join(CLAIMS_FOLDER, f"{claim['claim_id']}.json"), "w") as file:
        json.dump(claim, file, indent=2)
