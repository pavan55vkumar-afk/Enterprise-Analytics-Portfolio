"""Customer replies: a standard one, and an optional AI draft for a person to check."""
import os

MODEL = "gemini-flash-latest"
RULES = ("You draft short replies for a support team. Use only the details given. "
         "Do not promise a date, a refund or a cause. Plain English, under 100 words, no subject line.")


def standard(ticket):
    if ticket["late"]:
        news = "This is taking longer than it should, and I'm sorry about that. Your ticket is now at the front of our queue."
    else:
        news = "We're still working on this and haven't forgotten you."
    return (f"Hi,\n\nThank you for your patience with ticket {ticket.name} ({ticket['category'].lower()}). "
            f"{news} I'll write again as soon as I have an update.\n\nKind regards,\nSupport team")


def ai_available():
    return bool(os.environ.get("GEMINI_API_KEY"))


def ai_draft(ticket):
    from google import genai
    from google.genai import types

    details = (f"Ticket {ticket.name}. Type: {ticket['category']}. Priority: {ticket['priority']}. "
               f"Hours open: {ticket['hours']:.0f}. Target: {ticket['target_hours']} hours.")
    with genai.Client(api_key=os.environ["GEMINI_API_KEY"]) as client:
        answer = client.models.generate_content(
            model=MODEL, contents=details,
            config=types.GenerateContentConfig(system_instruction=RULES, temperature=0.3))
    if not answer.text:
        raise ValueError("empty reply")
    return answer.text
