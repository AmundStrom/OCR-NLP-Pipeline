import json
import requests
from pathlib import Path

import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import settings
import utils

def _run_gpt_img_classification(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    b64_bytes = utils.file_to_base64(file_path)


    # Request headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.API_KEY}"
    }

    # Build request body
    doc = None
    if suffix == ".jpg":
        doc = "data:image/jpeg;base64"
    if suffix == ".jpeg":
        doc = "data:image/jpeg;base64"
    if suffix == ".pdf":
        doc = "data:application/pdf;base64"

    payload_input = [{
        "role": "user",
        "content": [
            {
                "type": "input_text",
                "text": "Classify the given receipt image into one of the following account names: " + ", ".join(acc_names) + \
                        "\n\nProvide only the account name as the answer.",
            },
            {
                "type": "input_image",
                "image_url": f"{doc},{b64_bytes}",
            },
        ],
    }],

    # Request body
    payload = {
        "model": "gpt-5-mini",
        "input" : payload_input
    }

    # Print result
    if response.status_code != 200:
        print("Status:", response.status_code)
        return

    # Send POST request
    response = requests.post(settings.GPT_URL, headers=headers, data=json.dumps(payload))

    all_text = []

    data = response.json()
    for item in data.get("output", []):
        for part in item.get("content", []):
            if part.get("type") == "output_text":
                all_text.append(part.get("text"))

    return " ".join(all_text)

def run_gpt_classification(rec_text: str, acc_names: list[str]) -> str:

    # Request headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.API_KEY}"
    }


    payload_input = \
        "Given the receipt text: " + rec_text + \
        "\n\nClassify it into one of the following account names: " + ", ".join(acc_names) + \
        "\n\nProvide only the account name as the answer."
    
    # Request body
    payload = {
        "model": "gpt-5-mini",
        "input" : payload_input
    }

    # Send POST request
    response = requests.post(settings.GPT_URL, headers=headers, data=json.dumps(payload))

    # Print result
    if response.status_code != 200:
        print("Status:", response.status_code)
        return

    all_text = []

    data = response.json()
    for item in data.get("output", []):
        for part in item.get("content", []):
            if part.get("type") == "output_text":
                all_text.append(part.get("text"))

    return " ".join(all_text)

if __name__ == "__main__":
    s = sys.stdin.read()
    s_list = s.split()
    rec_text = " ".join(s_list)

    acc_names = utils.load_account_names()
    result = run_gpt_classification(rec_text, acc_names)
    print(result)