import json
import re
from datetime import date, datetime


DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%B %d, %Y", "%b %d, %Y", "%B %d %Y", "%b %d %Y"]


#load policies from JSON file
def load_policies():
    with open("data/policies.json", "r") as file:
        return json.load(file)


#find a policy using the policy number
def find_policy(policy_number):
    policies = load_policies()
    policy_number = policy_number.strip().upper()

    for policy in policies:
        if policy["policy_number"] == policy_number:
            return policy

    return None


#turn many date styles into a date object (returns None if it cannot be read)
def parse_date(text):
    text = re.sub(r"(\d+)(st|nd|rd|th)\b", r"\1", text.strip(), flags=re.IGNORECASE)

    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(text, date_format).date()
        except ValueError:
            continue

    return None


#check if the policy is active
def check_policy_status(policy):
    if policy["status"] != "Active":
        return False, f"This policy is {policy['status'].lower()}. Please check your policy information or contact your insurance provider."

    return True, "Policy is active."


#check that the date of birth matches the policyholder
def verify_dob(policy, text):
    dob = parse_date(text)
    return dob is not None and dob.isoformat() == policy["dob"]


#check the incident date is real, not in the future, and inside the coverage period
def check_incident_date(policy, text):
    incident = parse_date(text)

    #if the user leaves out the year, assume the current year
    if incident is None and not re.search(r"\d{4}", text):
        incident = parse_date(f"{text.strip()}, {date.today().year}")

    if incident is None:
        return False, "I couldn't read that date. Please use the format YYYY-MM-DD."

    if incident > date.today():
        return False, "The incident date can't be in the future. Please check the date and try again."

    start_date = datetime.strptime(policy["start_date"], "%Y-%m-%d").date()
    end_date = datetime.strptime(policy["end_date"], "%Y-%m-%d").date()

    if incident < start_date or incident > end_date:
        return False, "The incident date is outside the coverage period for this policy. Please check the date and try again."

    return True, incident.isoformat()


#optional time of the incident, saved as HH:MM
def check_time(text):
    for time_format in ["%H:%M", "%I:%M %p", "%I:%M%p", "%I %p", "%I%p"]:
        try:
            return True, datetime.strptime(text.strip().upper(), time_format).strftime("%H:%M")
        except ValueError:
            continue

    return False, "I couldn't read that time. Please use a format like 3:30 PM or 15:30, or press Enter to skip."


#basic phone check, saved as XXX-XXX-XXXX
def check_phone(text):
    digits = re.sub(r"\D", "", text)

    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]

    if len(digits) != 10:
        return False, "Please enter a valid phone number."

    return True, f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"


#basic email check
def check_email(text):
    email = text.strip()

    if re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)*\.[A-Za-z]{2,}", email):
        return True, email

    return False, "That doesn't look like a valid email. Please enter your email again."


#warn if the policy says a type of loss is not covered (the claim is still recorded)
def coverage_note(policy, loss_type):
    key = loss_type.strip().lower()
    coverage = policy.get("coverage", {})

    if key in coverage and not coverage[key]:
        return f"Note: this policy does not list {key} coverage. I'll still record your claim so it can be reviewed."

    return None
