"""Optional local text-to-speech helper. The web frontend uses browser speech synthesis."""
from gtts import gTTS
from pathlib import Path
import os


def speak(text: str):
    output = Path(__file__).resolve().parent / "response.mp3"
    gTTS(text=text, lang="en").save(str(output))
    os.startfile(str(output))
