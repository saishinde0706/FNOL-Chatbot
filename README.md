FNOL Chatbot

Conversation Flow

- Start Conversation
The user starts the conversation by saying that they want to file an insurance claim.
Example:
User: "I want to file a claim."
The chatbot recognizes that the user wants to submit an FNOL and starts the claim process.
Bot: "I can help you file an insurance claim. What is your policy number?"

- Policy Verification
The user provides their policy number. The chatbot checks the policy number against the dummy policy dataset.
If the policy is found, the chatbot checks that it is active and asks the user to verify their date of birth.
If the policy cannot be found, the chatbot asks the user to check their policy number and try again.
Example:
Bot: "I couldn't find that policy number. Please check the number and try again."

- Incident Information
Once the policy is verified, the chatbot collects information about the incident.
The information collected includes:
Date of the incident
Time of the incident (optional)
Type of loss
Description of what happened
Location of the incident

**chatbot will ask these questions one at a time.

- Claimant Information
The chatbot collects the user's contact information.
This includes:
Phone number
Email address
Additional Information

**additional questions about the incident:

Was a police report filed?
Were there any injuries?
Was a third party involved?
Incident Date Validation

- The chatbot checks that the incident date falls within the start and end dates of the user's policy.
If the incident date is outside of the policy coverage period, the chatbot asks the user to check the date again.
Example:
Bot: "The incident date is outside the coverage period for this policy. Please check the date and try again."

- Confirmation
After all the information has been collected, the chatbot shows the user a summary of their claim.
The user can review the information and either confirm it or correct something before submitting.
Example:
Bot: "Please review your claim information and confirm that everything is correct."

- Claim Submission
Once the user confirms the information, the chatbot generates a unique claim ID and creates the final claim record in JSON format.
The status of a successfully submitted claim will be set to:
FNOL_submitted



Edge Cases

- Invalid Policy Number
If the user enters a policy number that is not in the dataset, the chatbot should let them know and ask them to try again.
Example:
User: "POL999999"
Bot: "I couldn't find that policy number. Please check it and try again."

- Inactive Policy
If the policy is inactive, the chatbot should let the user know that the policy is no longer active.
Example:
Bot: "This policy has expired. Please check your policy information or contact your insurance provider."

- Missing Information
If the user does not provide an answer to a required question, the chatbot should ask for the information again.
Example:
User: "I don't know."
Bot: "I still need the date of the incident to continue. What date did the incident happen?"

- Invalid Email
If the user enters an email that does not look valid, the chatbot should ask them to enter it again.
Example:
User: "john@email"
Bot: "That doesn't look like a valid email. Please enter your email again."

- Invalid Phone Number
If the user enters an invalid phone number, the chatbot should ask them to provide a valid one.
Example:
User: "123"
Bot: "Please enter a valid phone number."

- Unexpected Response
If the chatbot does not understand the user's answer, it should try asking the question again in a simpler way.
Example:
Bot: "Were there any injuries? Please answer Yes or No."
User: "I'm not sure what you mean."
Bot: "Did anyone get injured during the incident? Please answer Yes or No."

- Correcting Information
If the user notices that they entered something incorrectly during the confirmation step, they should be able to correct it before submitting the claim.
Example:
User: "The location is wrong."
Bot: "No problem. What is the correct location?"


Validation Rules
Policy number exists in policies.json
Policy status is active
Incident date falls between the policy's start_date and end_date
Required information cannot be blank
Email has a basic valid format
Phone number has a basic valid format
DOB matches the policyholder's DOB


Claim Output
{
  "claim_id": "CLM100001",
  "policy_number": "POL123456",
  "incident": {
    "date": "2026-09-01",
    "type": "Auto",
    "description": "Rear-ended at a stoplight",
    "location": "New Brunswick, NJ"
  },
  "claimant": {
    "phone": "555-123-4567",
    "email": "maya@gmail.com"
  },
  "status": "FNOL_SUBMITTED"
}

