import random

STAPLE_QUESTIONS = [
    ("staple_1", "Tell me about a challenging bug you fixed recently. What made it hard and how did you debug it?"),
    ("staple_2", "Describe a time you disagreed with a teammate. How did you handle it?"),
    ("staple_3", "Walk me through a system you designed end-to-end."),
    ("staple_4", "What are your go-to strategies for improving code performance?"),
    ("staple_5", "How do you ensure code quality and reliability in production?"),
    ("staple_6", "What trade-offs do you consider when choosing data structures?"),
    ("staple_7", "How would you explain asynchronous programming to a new teammate?"),
    ("staple_8", "What’s your approach to writing tests and measuring coverage?"),
]

def sample_staple(n=3):
    return random.sample(STAPLE_QUESTIONS, k=min(n, len(STAPLE_QUESTIONS)))