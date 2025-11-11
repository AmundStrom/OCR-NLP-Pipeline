import cv2
import pytesseract as PyTesseract
from pathlib import Path
from pdf2image import convert_from_path
import numpy as np

import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT) 

import settings
import utils

PyTesseract.pytesseract.tesseract_cmd = settings.PYTESSERACT_PATH

def run_tesseract(file_path: Path) -> str:

    if file_path.suffix.lower() == ".pdf":
        POPPLER_PATH = settings.POPPLER_PATH
        pages = convert_from_path(
            str(file_path),
            first_page=1,
            last_page=1,
            poppler_path=POPPLER_PATH,
        )
        if not pages:
            return []

        pil_img = pages[0]                         # first page as PIL image
        img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    else:
        # Normal image
        img = cv2.imread(str(file_path))
        if img is None:
            raise FileNotFoundError(f"Could not read image: {file_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    thresh = cv2.adaptiveThreshold(gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 9)

    config = r"--oem 3 --psm 6"

    data = PyTesseract.image_to_data(thresh, config=config, output_type=PyTesseract.Output.DICT, lang="nor+eng")

    all_texts = []
    for i in range(len(data["text"])):
        if int(data["conf"][i]) > 60:  # confidence threshold
            all_texts.append(data["text"][i])

    return " ".join(all_texts)

if __name__ == "__main__":
    image_path = sys.argv[1]  # first argument is the file path
    result = run_tesseract(Path(image_path))
    print(result)