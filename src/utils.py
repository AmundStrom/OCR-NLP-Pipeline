import re
import math
import base64
import pandas as pd
from pathlib import Path
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter

DF_PATH = Path(__file__).parent.parent / "excel.xlsx"

def print_keys(data, indent=0):
    if isinstance(data, dict):
        for key, value in data.items():
            print("  " * indent + f"- {key}")
            print_keys(value, indent + 1)
    elif isinstance(data, list):
        print("  " * indent + f"[list of {len(data)} items]")
        for item in data:
            print_keys(item, indent + 1)

# Convert local FILE to base64
def file_to_base64(file_path: Path) -> str:

    # If it's a PDF, extract only the first page
    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(str(file_path))
        writer = PdfWriter()
        writer.add_page(reader.pages[0])

        buf = BytesIO()
        writer.write(buf)
        pdf_bytes = buf.getvalue()
        return base64.b64encode(pdf_bytes).decode("utf-8")

    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def convert_string_to_list(inputString: str) -> list:
    """
    Convert a multiline string into a list of lines, excluding empty lines.
    """
    trimmedString = inputString.strip()
    lineList = trimmedString.split("\n")
    validLines = []
    for line in lineList:
        trimmedLine = line.strip()
        if trimmedLine != "":
            validLines.append(trimmedLine)
    return validLines

def load_accounts() -> list[dict]:
    with pd.ExcelFile(DF_PATH, engine="openpyxl") as xf:
        df = pd.read_excel(xf)

        saf_t_accounts = df.to_dict(orient="records")
    return saf_t_accounts

def load_account_saft() -> list[str]:
    with pd.ExcelFile(DF_PATH, engine="openpyxl") as xf:
        df = pd.read_excel(xf)

        saf_t_accounts = df.to_dict(orient="records")
    acc_names = []
    for line in saf_t_accounts:
        acc_names.append(line["SAF-T Standard Account"])

    cleaned = []
    seen = set()

    for x in acc_names:
        # 1) skip NaN / None / non-strings
        if x is None:
            continue
        if isinstance(x, float) and math.isnan(x):
            continue
        if not isinstance(x, str):
            continue

        # 2) remove leading numbers (1–3 digits) + space, e.g. "70 "
        text = re.sub(r'^\s*\d{1,3}\s+', '', x)

        # 3) de-duplicate while preserving order
        if text not in seen:
            seen.add(text)
            cleaned.append(text)

    return cleaned

def load_account_names() -> list[str]:
    with pd.ExcelFile(DF_PATH, engine="openpyxl") as xf:
        df = pd.read_excel(xf)

        saf_t_accounts = df.to_dict(orient="records")
        acc_names = []
        for line in saf_t_accounts:
            acc_names.append(line["Name"])
    return acc_names

