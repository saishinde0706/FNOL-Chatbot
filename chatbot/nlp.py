import os
import re
from datetime import date

from chatbot.validation import parse_date


CLAIM_WORDS = ["claim", "accident", "crash", "collision", "hit", "damage", "damaged",
               "stolen", "theft", "fire", "flood", "flooded", "broke into", "rear-ended"]

#checked in order, so "my car was stolen" is Theft and not Auto
LOSS_KEYWORDS = {
    "Theft": ["stolen", "theft", "robbed", "burglar", "break-in", "broke into"],
    "Fire": ["fire", "burned", "smoke"],
    "Flood": ["flood", "flooded", "water damage", "burst pipe"],
    "Auto": ["car", "vehicle", "collision", "rear-ended", "crash", "accident", "bumper"],
    "Home": ["roof", "house", "home", "storm"],
}

MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]

NEGATIVE_WORDS = ["scared", "upset", "angry", "frustrated", "terrible", "awful", "hurt",
                  "injured", "stressed", "worried", "panic", "devastated", "furious"]


#decide if the user wants to file a claim
def detect_intent(text):
    pattern = r"\b(" + "|".join(re.escape(word) for word in CLAIM_WORDS) + r")\b"

    if re.search(pattern, text.lower()):
        return "FNOL"

    return "OTHER"


def find_date(text):
    patterns = [
        r"\b\d{4}-\d{2}-\d{2}\b",
        r"\b\d{1,2}/\d{1,2}/\d{4}\b",
        r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}(?:st|nd|rd|th)?(?:, \d{4})?",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            raw = match.group(0)
            parsed = parse_date(raw)

            #if the year is missing, assume the current year
            if parsed is None and not re.search(r"\d{4}", raw):
                parsed = parse_date(f"{raw}, {date.today().year}")

            if parsed:
                return parsed.isoformat()

    return None


def find_location(text):
    pattern = r"\b(?:in|at|near)\s+((?:[A-Z][\w'.-]*)(?:\s+[A-Z][\w'.-]*)*(?:,\s*[A-Z]{2}\b)?)"

    for match in re.finditer(pattern, text):
        place = match.group(1).strip()

        if place.split()[0].lower().rstrip(",") not in MONTHS:
            return place

    return None


def find_loss_type(text):
    lowered = text.lower()

    for loss_type, words in LOSS_KEYWORDS.items():
        if any(re.search(rf"\b{re.escape(word)}\b", lowered) for word in words):
            return loss_type

    return None


#pull useful details out of free text so the bot does not have to ask for them again
def extract_entities(text):
    entities = {}

    policy = re.search(r"\bPOL\d{6}\b", text, re.IGNORECASE)
    email = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}", text)
    phone = re.search(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", text)

    if policy:
        entities["policy_number"] = policy.group(0).upper()
    if email:
        entities["email"] = email.group(0)
    if phone:
        entities["phone"] = phone.group(0)

    incident_date = find_date(text)
    location = find_location(text)
    loss_type = find_loss_type(text)

    if incident_date:
        entities["incident_date"] = incident_date
    if location:
        entities["location"] = location
    if loss_type:
        entities["incident_type"] = loss_type

    return entities


#sentiment uses the OpenAI API when a key is set, otherwise a simple keyword check
def detect_sentiment(text):
    if os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI

            client = OpenAI()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Classify the sentiment of the user's message as exactly one word: positive, neutral, or negative."},
                    {"role": "user", "content": text},
                ],
                max_tokens=3,
                temperature=0,
            )
            label = response.choices[0].message.content.strip().lower()

            if label in ("positive", "neutral", "negative"):
                return label
        except Exception:
            pass

    lowered = text.lower()

    if any(word in lowered for word in NEGATIVE_WORDS):
        return "negative"

    return "neutral"
