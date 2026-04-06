import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY or API_KEY == "your_actual_api_key_here":
    print("API key not set correctly in .env")
    exit(1)

client = genai.Client(api_key=API_KEY)

try:
    print("Listing models...")
    for m in client.models.list():
        print(f"Model: {m}")
except Exception as e:
    print(f"Error listing models: {e}")
