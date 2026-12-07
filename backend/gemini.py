"""Compatibility wrapper retained for the original project scripts."""
from chain import ask_with_chain


def ask_gemini(question: str) -> str:
    return ask_with_chain(question)
