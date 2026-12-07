"""Optional terminal microphone test. Main voice interaction is in frontend/index.html."""
import speech_recognition as sr
from gemini import ask_gemini
from tts import speak

recognizer = sr.Recognizer()

if __name__ == "__main__":
    print("Voice assistant started. Say 'stop' to exit.")
    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening...")
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
            question = recognizer.recognize_google(audio)
            print("You:", question)
            if question.lower().strip() in {"stop", "exit", "quit"}:
                print("Goodbye!")
                break
            answer = ask_gemini(question)
            print("Assistant:", answer)
            speak(answer)
        except sr.WaitTimeoutError:
            print("I didn't hear anything. Please try again.")
        except Exception as exc:
            print(f"Voice test error: {exc}")
