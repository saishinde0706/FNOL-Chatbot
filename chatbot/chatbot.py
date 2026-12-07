import json
import logging
import os

from chatbot.claim_output import build_claim, save_claim
from chatbot.nlp import detect_intent, detect_sentiment, extract_entities
from chatbot.validation import (check_email, check_incident_date, check_phone, check_policy_status, check_time, coverage_note, find_policy, verify_dob)


os.makedirs("logs", exist_ok=True)
logging.basicConfig(filename="logs/chatbot.log", level=logging.INFO, format="%(asctime)s %(message)s")

YES_ANSWERS = ["yes", "y", "yeah", "yep", "yup"]
NO_ANSWERS = ["no", "n", "nope", "nah"]
UNKNOWN_ANSWERS = ["i don't know", "i dont know", "idk", "not sure", "unknown"]

#words the user can say at the confirmation step to pick what to change
CORRECTION_WORDS = {
    "incident_date": ["date"],
    "incident_time": ["time"],
    "incident_type": ["type", "loss"],
    "description": ["description", "describe", "what happened"],
    "location": ["location", "where", "address"],
    "phone": ["phone", "number"],
    "email": ["email"],
    "police_report": ["police", "report"],
    "injuries": ["injur"],
    "third_party": ["third", "party", "other person"],
}


#print and log what the bot says
def say(text):
    print(f"Bot: {text}")
    logging.info(f"BOT: {text}")


#read and log what the user says (type quit at any time to leave)
def listen():
    answer = input("You: ").strip()
    logging.info(f"USER: {answer}")

    if answer.lower() in ("quit", "exit"):
        say("Okay, goodbye. You can come back any time to file a claim.")
        raise SystemExit

    return answer


def check_text(answer):
    return True, answer.strip()


def check_loss_type(answer):
    return True, answer.strip().title()


def yes_no_check(retry_question):
    def check(answer):
        lowered = answer.strip().lower()

        if lowered in YES_ANSWERS:
            return True, "Yes"
        if lowered in NO_ANSWERS:
            return True, "No"

        return False, retry_question

    return check


#every question the bot asks, in order
def build_fields(policy):
    return [
        {"key": "incident_date", "label": "date of the incident",
         "question": "What date did the incident happen? (YYYY-MM-DD)",
         "check": lambda answer: check_incident_date(policy, answer)},
        {"key": "incident_time", "label": "time of the incident",
         "question": "What time did it happen? (optional, press Enter to skip)",
         "optional": True, "check": check_time},
        {"key": "incident_type", "label": "type of loss",
         "question": "What type of loss was this? (for example Auto, Home, Theft, Fire)",
         "check": check_loss_type},
        {"key": "description", "label": "description",
         "question": "Please describe what happened.", "check": check_text},
        {"key": "location", "label": "location",
         "question": "Where did the incident happen?", "check": check_text},
        {"key": "phone", "label": "phone number",
         "question": "What is your phone number?", "check": check_phone},
        {"key": "email", "label": "email address",
         "question": "What is your email address?", "check": check_email},
        {"key": "police_report", "label": "police report answer",
         "question": "Was a police report filed? (Yes/No)",
         "check": yes_no_check("Was a police report filed? Please answer Yes or No.")},
        {"key": "injuries", "label": "injuries answer",
         "question": "Were there any injuries? (Yes/No)",
         "check": yes_no_check("Did anyone get injured during the incident? Please answer Yes or No.")},
        {"key": "third_party", "label": "third party answer",
         "question": "Was another person or party involved? (Yes/No)",
         "check": yes_no_check("Was anyone else involved in the incident? Please answer Yes or No.")},
    ]


#ask one question until the answer is valid
def ask_field(field, prompt=None):
    say(prompt or field["question"])

    while True:
        answer = listen()

        if answer == "" or answer.lower() in UNKNOWN_ANSWERS:
            if field.get("optional"):
                return ""

            say(f"I still need the {field['label']} to continue. {field['question']}")
            continue

        ok, result = field["check"](answer)

        if ok:
            return result

        say(result)


def start_conversation():
    say("Welcome to the FNOL Chatbot! I can help you file an insurance claim. How can I help you today?")

    while True:
        text = listen()

        if detect_intent(text) == "FNOL":
            if detect_sentiment(text) == "negative":
                say("I'm sorry that happened. Let's get your claim started.")
            else:
                say("I can help you file an insurance claim.")

            return extract_entities(text)

        say("I can only help with filing an insurance claim. Would you like to file one? (type quit to exit)")


def verify_identity(policy):
    say("Thanks. To verify your identity, what is your date of birth? (YYYY-MM-DD)")

    for attempt in range(3):
        if verify_dob(policy, listen()):
            say("Thank you, you're verified.")
            return True

        if attempt < 2:
            say("That doesn't match our records. Please try your date of birth again.")

    say("I couldn't verify your identity. Please contact your insurance provider for help.")
    return False


def verify_policy(entities):
    policy_number = entities.get("policy_number")

    for attempt in range(3):
        if not policy_number:
            say("What is your policy number?")
            policy_number = listen()

        policy = find_policy(policy_number)

        if policy is None:
            say("I couldn't find that policy number. Please check the number and try again.")
            policy_number = None
            continue

        ok, message = check_policy_status(policy)

        if not ok:
            say(message)
            return None

        return policy if verify_identity(policy) else None

    say("I wasn't able to find your policy. Please contact your insurance provider for help.")
    return None


def collect_claim(policy, entities):
    fields = build_fields(policy)
    values = {}

    for field in fields:
        key = field["key"]
        value = None

        #use details the user already gave in their first message
        if key in entities:
            ok, result = field["check"](entities[key])

            if ok:
                value = result
                say(f"I picked up the {field['label']} from your message: {result}")
            else:
                say(result)

        if value is None:
            value = ask_field(field)

        values[key] = value

        if key == "incident_type":
            note = coverage_note(policy, value)
            if note:
                say(note)

        if key == "description" and detect_sentiment(value) == "negative":
            say("I'm sorry you're dealing with this. I'll keep the rest of the questions quick.")

    return fields, values


def show_summary(values, fields):
    say("Please review your claim information.")

    for field in fields:
        print(f"  {field['label'].capitalize()}: {values.get(field['key']) or 'Not provided'}")


def find_field_to_correct(answer, fields):
    for key, words in CORRECTION_WORDS.items():
        if any(word in answer for word in words):
            return next(field for field in fields if field["key"] == key)

    return None


#let the user confirm or fix anything before submitting
def confirm_claim(fields, values):
    while True:
        show_summary(values, fields)
        say("Is everything correct? Type Yes to submit, or tell me what to change (for example: location).")
        answer = listen().lower()

        if answer in YES_ANSWERS + ["correct", "confirm"]:
            return values

        field = find_field_to_correct(answer, fields)

        if field is None:
            say("Which item would you like to change? For example: date, location, phone, or email.")
            continue

        values[field["key"]] = ask_field(field, f"No problem. What is the correct {field['label']}?")


def run_chatbot():
    entities = start_conversation()
    policy = verify_policy(entities)

    if policy is None:
        return

    fields, values = collect_claim(policy, entities)
    values = confirm_claim(fields, values)

    claim = build_claim(policy["policy_number"], values)
    save_claim(claim)

    say(f"Your claim has been submitted. Your claim ID is {claim['claim_id']}.")
    print(json.dumps(claim, indent=2))
    logging.info(f"CLAIM SAVED: {claim['claim_id']}")
