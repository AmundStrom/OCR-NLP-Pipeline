from pathlib import Path
from paddleocr import PaddleOCR
from pdf2image import convert_from_path
import numpy as np

import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT) 

import settings
import utils

def run_paddleocr(file_path: Path) -> str:
    ocr = PaddleOCR(lang='en', use_textline_orientation=True)

    if file_path.suffix.lower() == ".pdf":
        # Convert only the first page of the PDF to an image
        POPPLER_PATH = settings.POPPLER_PATH
        pages = convert_from_path(str(file_path), first_page=1, last_page=1, poppler_path=POPPLER_PATH)
        if not pages:
            return ""
        img = np.array(pages[0])
        result = ocr.predict(img)
    else:
        # For normal images you can just pass the path
        result = ocr.predict(str(file_path))

    all_texts = []

    for res in result:
        data = res.json
        rec_texts = data["res"]["rec_texts"]    # list of strings
        all_texts.extend(rec_texts)
    
    return " ".join(all_texts)
    return all_texts

if __name__ == "__main__":
    image_path = sys.argv[1]  # first argument is the file path
    result = run_paddleocr(Path(image_path))
    print(result)