from validation import validate_policy


def begin_claim():
    print("Welcome to the FNOL Chatbot!")
    print("I can help you file an insurance claim.")
    print()

    #get policy information
    policy_number = input("What is your policy number?: ")
    incident_date = input("What date did the incident happen? (YYYY-MM-DD): ")

    #validate the policy
    valid, message = validate_policy(
        policy_number,
        incident_date
    )

    if not valid:
        print(message)
        return

    print(message)
    print()

    #collect incident information
    incident_type = input("What type of incident was this?: ")

    description = input( "Please describe what happened: ")

    location = input("Where did the incident happen?: ")

    #collect claimant information
    phone = input( "What is your phone number?: ")
    email = input("What is your email address?: ")

    #additional questions
    police_report = input("Was a police report filed? (Yes/No): ")
    injuries = input("Were there any injuries? (Yes/No): ")
    third_party = input("Was another person involved? (Yes/No): ")

    print()
    print("Thank you! I have collected your claim information.")


if __name__ == "__main__":
    begin_claim()