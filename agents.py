"""The three AI steps, and the function that runs them in order."""

import guides
import llm

CATEGORIES = ["hardware", "software", "network", "account", "security"]
URGENCIES = ["low", "medium", "high"]
NO_GUIDE = "none"


def shape(**fields):
    """Build the JSON schema that the model's reply must follow."""
    return {"type": "object", "properties": fields, "required": list(fields)}


def sort_ticket(ticket):
    """AI 1: decide what kind of problem it is and how urgent it is."""
    answer = llm.ask(
        "You sort IT help desk tickets.\n"
        "hardware: a physical part, a screen, a printer, or a PC that won't turn on.\n"
        "software: Windows, apps, drivers, updates, or blue screens.\n"
        "network: wifi, internet, or connection problems.\n"
        "account: passwords, logins, or locked accounts.\n"
        "security: viruses, scams, suspicious emails, or stolen devices.\n"
        "Urgency is high if the person can't work, data may be lost, or there is a "
        "security risk. It is low for questions and small annoyances. Otherwise medium.",
        ticket,
        shape(category={"type": "string", "enum": CATEGORIES},
              urgency={"type": "string", "enum": URGENCIES}),
    )

    if answer["category"] == "security":
        answer["urgency"] = "high"
    return answer

def find_fix(ticket, options):
    """AI 2: pick the best guide and write a reply using only that guide."""
    text = "\n\n".join(f"GUIDE NAME: {name}\n{body}" for name, body in options.items())
    return llm.ask(
        "You are an IT support technician. Pick the one guide that fits the ticket and "
        "write a short, friendly reply with numbered steps. Use only steps from that guide. "
        f"If no guide fits, set guide to '{NO_GUIDE}' and leave reply empty.",
        f"TICKET:\n{ticket}\n\n{text}",
        shape(guide={"type": "string", "enum": [*options, NO_GUIDE]},
              reply={"type": "string"}),
    )


def check_reply(ticket, guide, reply):
    """AI 3: compare the reply with the guide before a person sees it."""
    return llm.ask(
        "You review IT support replies. Set approved to true only if the reply fits the "
        "ticket and every step comes from the guide. Otherwise set it to false. "
        "Give the reason in one sentence.",
        f"TICKET:\n{ticket}\n\nGUIDE:\n{guide}\n\nREPLY:\n{reply}",
        shape(approved={"type": "boolean"}, reason={"type": "string"}),
    )


def run(ticket, progress=lambda message: None):
    """Send one ticket through all three steps."""
    progress("Step 1 of 3: sorting the ticket...")
    result = {"ticket": ticket, **sort_ticket(ticket),
              "guide": NO_GUIDE, "reply": "", "escalate": True, "reason": ""}

    # Rule in code, not AI: a person always handles security tickets.
    if result["category"] == "security":
        result["reason"] = "Security tickets always go to a person."
        return result

    options = guides.search(ticket)
    if not options:
        result["reason"] = "No guide matches this ticket."
        return result

    progress("Step 2 of 3: writing a reply...")
    fix = find_fix(ticket, options)
    if fix["guide"] not in options or not fix["reply"].strip():
        result["reason"] = "No guide matches this ticket."
        return result
    result.update(guide=fix["guide"], reply=fix["reply"])

    progress("Step 3 of 3: checking the reply...")
    try:
        check = check_reply(ticket, options[fix["guide"]], fix["reply"])
    except llm.ModelError:
        result["reason"] = "The check didn't finish, so a person should review this."
        return result
    result.update(escalate=not check["approved"], reason=check["reason"])
    return result
