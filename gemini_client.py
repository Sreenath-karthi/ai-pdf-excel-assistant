import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in .env")

client = genai.Client(api_key=GOOGLE_API_KEY)

MODEL_NAME = "models/gemini-2.5-flash"


def ask_gemini_stream(prompt: str):
    """
    Correct streaming implementation for google-genai SDK
    """
    stream = client.models.generate_content_stream(
        model=MODEL_NAME,
        contents=prompt
    )

    for chunk in stream:
        if chunk.text:
            yield chunk.text
