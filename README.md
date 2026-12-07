FNOL Insurance Claims Chatbot

A text-based chatbot that guides a customer through a First Notice of Loss (FNOL). It detects when a user wants to file a claim, pulls details out of free-text messages, validates the policy against a dummy dataset, collects the remaining details one question at a time, and saves a standardized JSON claim record.

Features
Intent detection (keyword based) to recognize a claim request
Entity extraction from free text: policy number, incident date, location, loss type, phone, and email
Policy validation: policy exists, policy is active, date of birth matches, incident date is inside the coverage period and not in the future
Input validation with re-prompts for missing, unclear, or invalid answers (dates, phone, email, Yes/No)
Confirmation step where the user can correct any answer before submitting
Coverage note when a policy does not list the type of loss
Sentiment detection with the OpenAI API (falls back to a simple keyword check if no API key is set)
Conversation logging to logs/chatbot.log
Unique claim IDs (CLM100001, CLM100002, ...) and JSON claim records saved to claims/
Project structure
main.py starts the chatbot
chatbot.py conversation flow, questions, confirmation and correction
validation.py policy lookup and all validation rules
nlp.py intent detection, entity extraction, sentiment
claim_output.py claim ID generation and JSON output
data/policies.json dummy policy dataset
Setup
Install Python 3.8 or newer.
Put your policies.json file in a data/ folder next to main.py.
Optional, for OpenAI sentiment detection: pip install openai, then set your key with export OPENAI_API_KEY=your-key (never commit a key to GitHub).
Run python main.py.

Type quit at any time to leave.

Sample conversation
Bot: Welcome to the FNOL Chatbot! I can help you file an insurance claim. How can I help you today?
You: I want to file a claim, my car was rear-ended in New Brunswick, NJ on 2026-09-01. My policy is POL123456
Bot: I can help you file an insurance claim.
Bot: Thanks. To verify your identity, what is your date of birth? (YYYY-MM-DD)
You: 1990-01-01
Bot: That doesn't match our records. Please try your date of birth again.
You: 1985-06-15
Bot: Thank you, you're verified.
Bot: I picked up the date of the incident from your message: 2026-09-01
Bot: What time did it happen? (optional, press Enter to skip)
You:
Bot: I picked up the type of loss from your message: Auto
Bot: Please describe what happened.
You: I was rear-ended at a stoplight and I'm really upset
Bot: I'm sorry you're dealing with this. I'll keep the rest of the questions quick.
Bot: I picked up the location from your message: New Brunswick, NJ
Bot: What is your phone number?
You: 123
Bot: Please enter a valid phone number.
You: 555-123-4567
...
Bot: Is everything correct? Type Yes to submit, or tell me what to change (for example: location).
You: the location is wrong
Bot: No problem. What is the correct location?
You: Edison, NJ
...
Bot: Your claim has been submitted. Your claim ID is CLM100001.
Sample output
json
{
  "claim_id": "CLM100001",
  "policy_number": "POL123456",
  "incident": {
    "date": "2026-09-01",
    "time": "",
    "type": "Auto",
    "description": "I was rear-ended at a stoplight and I'm really upset",
    "location": "Edison, NJ"
  },
  "claimant": {
    "phone": "555-123-4567",
    "email": "maya@gmail.com"
  },
  "additional": {
    "police_report_filed": "Yes",
    "injuries": "No",
    "third_party_involved": "Yes"
  },
  "status": "FNOL_SUBMITTED",
  "submitted_at": "2026-12-07T05:22:41"
}
Edge cases handled

Invalid policy number, inactive or expired policy, wrong date of birth (three tries), incident date outside coverage or in the future, blank or "I don't know" answers, invalid email or phone, unclear Yes/No answers, unrelated messages, and corrections at the confirmation step.

Possible next steps

Multi-language support, a claims review dashboard, persistent storage (SQLite), and spaCy for stronger entity extraction.