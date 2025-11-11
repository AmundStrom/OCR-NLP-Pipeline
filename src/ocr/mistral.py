import requests
import json
from pathlib import Path

import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT) 

import settings
import utils

def run_mistral_ocr(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    b64_bytes = utils.file_to_base64(file_path)

    # Request headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.API_KEY}"
    }

    doc = None
    if suffix == ".jpg":
        doc = "data:image/jpeg;base64"
    if suffix == ".jpeg":
        doc = "data:image/jpeg;base64"
    if suffix == ".pdf":
        doc = "data:application/pdf;base64"

    # Body payload
    payload = {
        "model": "mistral-document-ai-2505",
        "document": {
            "type": "document_url",
            "document_url": f"{doc},{b64_bytes}"
        },
        "include_image_base64": True
    }

    # Send POST request
    response = requests.post(settings.MISTRAL_URL, headers=headers, data=json.dumps(payload))

    data = response.json()
    markdown = data["pages"][0]["markdown"]
    if not markdown:
        return [str(response.status_code)]
    
    return markdown

if __name__ == "__main__":
    image_path = sys.argv[1]  # first argument is the file path
    result = run_mistral_ocr(Path(image_path))
    print(result)