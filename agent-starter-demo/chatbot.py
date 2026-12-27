"""
Bright Future Academy - FAQ agent demo (v2, no API key needed)

A sellable pilot for a local business:
- answers repetitive questions from the business's own data file
  (English + common Roman Urdu wording, with typo tolerance)
- handles greetings / thanks / help
- can answer two topics in one message ("fees and timings?")
- captures a lead when a customer shares a mobile number
- logs questions it could not answer, so the owner sees what to add next
- never invents an answer it does not have

Run it:
    python chatbot.py          # chat in the terminal
    python chatbot.py --demo   # sample questions, automatic
    python web_app.py          # chat web page at http://localhost:8000
    python -m unittest         # automated tests

Customize for a client by editing academy_data.json only.
v3 (later, with a client): swap/augment keyword matching with an LLM
that answers only from the same data, and connect an official channel
(website widget / WhatsApp Business API). Keep the human fallback.
"""

import json
import re
import sys
from datetime import datetime, timezone
from difflib import get_close_matches
from pathlib import Path

BASE = Path(__file__).parent
DATA_FILE = BASE / "academy_data.json"
UNKNOWN_LOG = BASE / "unknown_questions.jsonl"
LEADS_LOG = BASE / "leads.jsonl"

STOP_WORDS = {
    "a", "an", "the", "is", "are", "do", "does", "i", "you", "we",
    "what", "how", "can", "please", "tell", "me", "about", "of", "to",
    "hai", "hain", "kya", "ka", "ki", "ke", "mein", "aur", "bhi",
}
GREETINGS = {"hi", "hello", "hey", "salam", "assalamualaikum", "aoa"}
THANKS = {"thanks", "thank", "shukriya", "jazakallah"}
PHONE_RE = re.compile(r"(?:\+?92|0)3\d{2}[- ]?\d{7}")


def load_data() -> dict:
    with DATA_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9+ ]", " ", text.lower())


def score_faq(question: str, faq: dict) -> float:
    q = normalize(question)
    words = {w for w in q.split() if w not in STOP_WORDS}
    score = 0.0
    used_words = set()
    for keyword in faq["keywords"]:
        if " " in keyword:
            if keyword in q:
                score += 4
                used_words.update(keyword.split())
        elif keyword in words:
            score += 3
            used_words.add(keyword)
    # Typo tolerance ("timngs" / "adress"), without double-counting a word
    # that already matched a similar keyword exactly.
    for keyword in faq["keywords"]:
        if " " not in keyword and len(keyword) >= 4 and keyword not in words:
            match = get_close_matches(keyword, words - used_words, n=1, cutoff=0.82)
            if match:
                score += 3
                used_words.add(match[0])
    return score


def _log(path: Path, record: dict) -> None:
    record = {"at": datetime.now(timezone.utc).isoformat(), **record}
    try:
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass  # Logging must never break the chat.


def answer_question(question: str, data: dict, log_unknown: bool = True) -> str:
    topics = ", ".join(faq["topic"] for faq in data["faqs"])
    words = set(normalize(question).split())

    # Lead capture: a shared mobile number is an action, not just a question.
    phone = PHONE_RE.search(question.replace(" ", ""))
    if phone:
        if log_unknown:
            _log(LEADS_LOG, {"phone": phone.group(0), "message": question})
        return (
            "Thank you! I've noted your number and "
            f"{data['human_contact']} will call you back during office hours. "
            f"Meanwhile, you can ask me about: {topics}."
        )

    scored = sorted(
        ((score_faq(question, faq), faq) for faq in data["faqs"]),
        key=lambda item: item[0],
        reverse=True,
    )
    best_score, best_faq = scored[0]

    if best_score >= 3:
        # Two clear topics in one message: answer both.
        second_score, second_faq = scored[1]
        if second_score >= 3 and second_score >= best_score - 1:
            return best_faq["answer"] + "\n\n" + second_faq["answer"]
        return best_faq["answer"]

    if words & GREETINGS:
        return (
            f"Hello! Welcome to {data['business_name']}. "
            f"You can ask me about: {topics}."
        )
    if words & THANKS:
        return "You're welcome! Anything else I can help with?"
    if "help" in words or "menu" in words:
        return f"I can answer questions about: {topics}. Try asking about fees or timings."

    if log_unknown:
        _log(UNKNOWN_LOG, {"question": question})
    return (
        "Sorry, I don't have that information yet. "
        f"I can help with: {topics}. "
        f"For other questions, please contact {data['human_contact']}."
    )


def run_demo(data: dict) -> None:
    samples = [
        "hi",
        "What are your fees and timings?",
        "fees kitni hai?",
        "Assalamualaikum, admission kab start hoga?",
        "timngs kya hain?",
        "Is there a discount for siblings?",
        "My number is 0300-1234567, please call me about admission",
        "Do you have a swimming pool?",
    ]
    for question in samples:
        print(f"Customer: {question}")
        print(f"Bot: {answer_question(question, data, log_unknown=False)}\n")


def run_chat(data: dict) -> None:
    print(f"Welcome to {data['business_name']}!")
    topics = ", ".join(faq["topic"] for faq in data["faqs"])
    print(f"Ask about: {topics}. Type 'quit' to exit.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"quit", "exit", "bye", "allah hafiz"}:
            print("Bot: Thanks for asking. Goodbye!")
            break
        if question:
            print(f"Bot: {answer_question(question, data)}\n")


if __name__ == "__main__":
    business_data = load_data()
    if "--demo" in sys.argv:
        run_demo(business_data)
    else:
        run_chat(business_data)
