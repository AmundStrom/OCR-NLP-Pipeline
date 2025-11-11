import os
from dotenv import load_dotenv
load_dotenv()  # will read ./.env

API_KEY=os.getenv("API_KEY", "")
GPT_URL=os.getenv("GPT_URL", "")
MISTRAL_URL=os.getenv("MISTRAL_URL", "")
POPPLER_PATH=os.getenv("POPPLER_PATH", "")
PYTESSERACT_PATH=os.getenv("PYTESSERACT_PATH", "")