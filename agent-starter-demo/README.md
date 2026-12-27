# FAQ Agent for a Local Business (Demo / Pilot)

A Python agent that answers a local academy's repetitive customer
questions — fees, timings, location, subjects, admission, trial class,
discount, teachers, online classes, transport, contact, results — from
one editable data file. It understands common English and Roman Urdu
wording, tolerates typos, answers two topics in one message, captures a
lead when a customer shares a mobile number, logs questions it could
not answer, and never invents an answer it does not have.

No API key, no installs, no cost to run this pilot.

## Run it

```bash
python web_app.py        # chat web page: http://localhost:8000
python chatbot.py        # chat in the terminal
python chatbot.py --demo # sample questions, automatic
python -m unittest       # automated tests
```

## Customize it for a client

Edit `academy_data.json`: business name, fees, timings, address,
subjects, policies, contact. Add a topic by copying one FAQ block and
changing its `keywords` and `answer`. No code change needed.

Never put invented fees, results, or policies in a real client's data —
only what the owner confirms.

## What "final product" still needs for a paying client

This is a complete demo/pilot. To sell it as a live service you also need:

1. The client's real data (above).
2. Hosting, so the web page is online 24/7 instead of on a laptop.
3. A channel customers already use: embed on their website, or the
   official WhatsApp Business API (check current pricing/rules;
   unofficial WhatsApp automation can get numbers banned).
4. Optionally, an LLM layer that answers only from the same data file,
   for more natural wording. That needs an API key and per-message cost,
   which the client should cover.

## Files

- `chatbot.py` — agent logic (matching, greetings, lead capture, logging)
- `academy_data.json` — everything the agent knows; edit this per client
- `web_app.py` — browser chat page for demos (stdlib only)
- `test_chatbot.py` — automated tests
- `unknown_questions.jsonl` / `leads.jsonl` — created at runtime; do not
  commit them (they can contain customer phone numbers)
