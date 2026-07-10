import json
import random
import urllib3
from typing import Optional


FALLBACK_QUOTES = [
    "The quick brown fox jumps over the lazy dog.",
    "Success is not final, failure is not fatal: it is the courage to continue that counts.",
    "The only way to do great work is to love what you do.",
    "In the middle of difficulty lies opportunity.",
    "Innovation distinguishes between a leader and a follower.",
    "The best time to plant a tree was 20 years ago. The second best time is now.",
    "Life is what happens when you're busy making other plans.",
    "The journey of a thousand miles begins with one step.",
    "Be yourself; everyone else is already taken.",
    "Code is like humor. When you have to explain it, it's bad.",
    "Talk is cheap. Show me the code.",
    "Any fool can write code that a computer can understand. Good programmers write code that humans can understand.",
    "First, solve the problem. Then, write the code.",
    "Experience is the name everyone gives to their mistakes.",
    "The only true wisdom is in knowing you know nothing.",
    "Do what you can, with what you have, where you are.",
    "It does not matter how slowly you go as long as you do not stop.",
    "Imagination is more important than knowledge. Knowledge is limited. Imagination encircles the world.",
    "Simplicity is the soul of efficiency.",
    "Perfection is achieved not when there is nothing more to add, but when there is nothing left to take away.",
    "The computer was born to solve problems that did not exist before.",
    "Before software can be reusable it first has to be usable.",
    "Make it work, make it right, make it fast.",
    "The best error message is the one that never shows up.",
    "One of my most productive days was throwing away a thousand lines of code.",
    "Programming is not about typing, it is about thinking.",
    "Strive not to be a success, but rather to be of value.",
    "The mind is everything. What you think you become.",
    "An unexamined life is not worth living.",
    "The only impossible journey is the one you never begin.",
    "What we achieve inwardly will change outer reality.",
    "Everything you can imagine is real.",
    "Whatever you are, be a good one.",
    "Turn your wounds into wisdom.",
    "The purpose of our lives is to be happy.",
    "You miss one hundred percent of the shots you never take.",
    "Whether you think you can or you think you cannot, you are right.",
    "I have not failed. I have just found ten thousand ways that will not work.",
    "A person who never made a mistake never tried anything new.",
    "Great things are done by a series of small things brought together.",
]


def get_fresh_quote(num_quotes: int = 1) -> Optional[str]:
    """
    Fetch a random quote from API, falling back to built-in quotes on failure.

    Args:
        num_quotes: Number of quotes to fetch (currently ignored, returns 1 quote)

    Returns:
        A random quote string, or None if all sources fail
    """
    try:
        http = urllib3.PoolManager(timeout=urllib3.Timeout(connect=2.0, read=3.0))
        response = http.request("GET", "https://dummyjson.com/quotes/random")

        if response.status == 200:
            data = json.loads(response.data.decode("utf-8"))
            quote = data.get("quote", "")
            if quote:
                return quote
    except Exception:
        pass

    return random.choice(FALLBACK_QUOTES)


def get_feedback_message(wpm: float, accuracy: float) -> str:
    """
    Generate feedback message based on typing performance.

    Args:
        wpm: Words per minute
        accuracy: Accuracy percentage (0-100)

    Returns:
        Feedback message string
    """
    # Poor accuracy gets special treatment
    if accuracy <= 60:
        messages = [
            "Accuracy is key! Slow down and focus on precision.",
            "Take your time - speed will come with accuracy.",
            "Remember: accuracy first, speed second!",
        ]
        return random.choice(messages)

    # Speed-based feedback (with good accuracy)
    if wpm < 20:
        messages = [
            "Everyone starts somewhere! Keep practicing.",
            "Rome wasn't built in a day. Keep typing!",
            "You're building muscle memory. Great start!",
        ]
    elif wpm < 40:
        messages = [
            "Nice progress! You're getting the hang of it.",
            "Solid foundation. Keep building on it!",
            "You're on your way to becoming a typing pro!",
        ]
    elif wpm < 60:
        messages = [
            "Great job! You're an above-average typist.",
            "Impressive speed! You're doing really well.",
            "You're in the fast lane now!",
        ]
    elif wpm < 80:
        messages = [
            "Excellent! You're a fast typist!",
            "Outstanding performance! Very impressive.",
            "You're typing at professional speeds!",
        ]
    else:
        messages = [
            "Phenomenal! You're a typing master!",
            "Incredible speed! Are you even human?",
            "Elite level typing! Absolutely amazing!",
        ]

    return random.choice(messages)

