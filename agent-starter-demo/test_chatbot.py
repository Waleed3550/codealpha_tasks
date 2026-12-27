"""Automated tests: run with  python -m unittest  (no installs needed)."""

import unittest

from chatbot import answer_question, load_data

DATA = load_data()


def ask(q):
    return answer_question(q, DATA, log_unknown=False)


class TestAgent(unittest.TestCase):
    def test_greeting(self):
        self.assertIn("Welcome", ask("hi"))
        self.assertIn("Welcome", ask("Assalamualaikum"))

    def test_fees_english_and_roman_urdu(self):
        self.assertIn("Rs 5,000", ask("What are your fees?"))
        self.assertIn("Rs 5,000", ask("fees kitni hai?"))
        self.assertIn("Rs 5,000", ask("How much do you charge per month?"))

    def test_timings_and_typo(self):
        self.assertIn("4pm to 8pm", ask("What are the timings?"))
        self.assertIn("4pm to 8pm", ask("timngs kya hain?"))

    def test_two_topics_one_message(self):
        reply = ask("What are your fees and timings?")
        self.assertIn("Rs 5,000", reply)
        self.assertIn("4pm to 8pm", reply)

    def test_admission_with_greeting(self):
        self.assertIn("Admissions are open", ask("Assalamualaikum, admission kab start hoga?"))
        self.assertIn("Admissions are open", ask("I want to join class 10 math"))

    def test_location_subjects_trial(self):
        self.assertIn("Main Road", ask("Where are you located?"))
        self.assertIn("Physics", ask("Which subjects do you teach?"))
        self.assertIn("trial", ask("Can I take a free trial class?").lower())

    def test_discount_teachers_online_contact(self):
        self.assertIn("sibling", ask("Is there a discount for siblings?").lower())
        self.assertIn("teachers", ask("Who are the teachers?").lower())
        self.assertIn("campus", ask("Do you offer online classes?").lower())
        self.assertIn("office hours", ask("What is your contact number?"))

    def test_lead_capture(self):
        self.assertIn("call you back", ask("My number is 0300-1234567, call me"))

    def test_unknown_does_not_guess(self):
        reply = ask("Do you have a swimming pool?")
        self.assertIn("don't have that information", reply)
        self.assertIn("fees", reply)  # tells the customer what it can do

    def test_thanks_and_help(self):
        self.assertIn("welcome", ask("thanks").lower())
        self.assertIn("fees", ask("help"))


if __name__ == "__main__":
    unittest.main()
