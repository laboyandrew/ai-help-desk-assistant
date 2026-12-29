"""Run this file to use the help desk assistant."""

import agents
import database
import llm


def show(result):
    print(f"\nCategory: {result['category']}   Urgency: {result['urgency']}")
    print(f"Guide:    {result['guide']}")
    if result["reply"]:
        print(f"\nSuggested reply:\n{result['reply']}")
    status = "NEEDS A PERSON" if result["escalate"] else "PASSED"
    print(f"\nCheck: {status}. {result['reason']}")


def decide(result):
    """A person always makes the final call."""
    if not result["reply"]:
        print("Escalated, because there is no reply to approve.")
        return "escalated"
    while True:
        choice = input("\nApprove this reply or escalate? (a/e): ").strip().lower()
        if choice in ("a", "e"):
            return "approved" if choice == "a" else "escalated"


def say(message):
    print(message, flush=True)


def main():
    print("AI Help Desk Assistant. Type a problem, 'history', or 'quit'.")
    while True:
        ticket = input("\nTicket: ").strip()
        if ticket.lower() == "quit":
            break
        if ticket.lower() == "history":
            for row in database.history():
                print("#{} [{}] {} | {} | {}".format(*row))
            continue
        if not ticket:
            continue
        try:
            result = agents.run(ticket, say)
        except llm.ModelError as error:
            print(error)
            continue
        show(result)
        database.save(result, decide(result))
        print("Saved.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
