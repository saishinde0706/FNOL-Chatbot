import json
from datetime import datetime


#load policies from JSON file
def load_policies():
    with open("data/policies.json", "r") as file:
        return json.load(file)


#find a policy using the policy number
def find_policy(policy_number):
    policies = load_policies()

    for policy in policies:
        if policy["policy_number"] == policy_number:
            return policy

    return None


#check if the policy is valid
def validate_policy(policy_number, incident_date):
    policy = find_policy(policy_number)

    #check if policy exists
    if policy is None:
        return False, "Policy number not found."

    #check if policy is active
    if policy["status"] != "Active":
        return False, f"Policy is currently {policy['status'].lower()}."

    #convert dates into datetime objects
    incident = datetime.strptime(incident_date, "%Y-%m-%d")
    start_date = datetime.strptime(policy["start_date"], "%Y-%m-%d")
    end_date = datetime.strptime(policy["end_date"], "%Y-%m-%d")

    #check if incident happened during coverage
    if incident < start_date or incident > end_date:
        return False, "Incident date is outside of the policy coverage period."

    return True, "Policy is valid."


#test the validation
if __name__ == "__main__":
    policy_number = input("Enter policy number: ")
    incident_date = input("Enter incident date (YYYY-MM-DD): ")

    valid, message = validate_policy(
        policy_number,
        incident_date
    )

    print(message)