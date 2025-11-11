#!/usr/bin/env python3
"""
Local OCR & NLP Pipeline — single‑file Flask app

What you get
- Clean, simple web UI at http://localhost:5000
- Three toggle groups:
  1) OCR engine: PyTesseract, PaddleOCR, Mistral (+ Execute)
  2) OCR Cleanup: On / Off (runs only if On) (+ Execute)
  3) NLP: TF‑IDF, Zero‑Shot‑Classification, GPT‑5‑mini (+ Execute)
- Execute All: runs the toggled steps in sequence and shows outputs

How to run
1) pip install flask
2) python app.py
3) Open http://localhost:5000

Hooking up your real programs
- Edit the `COMMANDS` dicts below to point to your own Python programs or shell commands.
- Each command is executed via subprocess; stdout is captured and shown in the UI.
- For quick testing, the built‑in demo fallbacks generate sample outputs if a command isn’t found.
"""

from __future__ import annotations
import os
import sys
import json
import shutil
import subprocess
from dataclasses import dataclass
from typing import Dict, List, Optional

import uuid
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# =============================
# Configuration — EDIT ME
# =============================

# Map friendly names to the command you want to run.
# You can point these to your own scripts, e.g. "python pytesseract_runner.py"
OCR_COMMANDS: Dict[str, List[str]] = {
    "pytesseract": [sys.executable, "ocr/tsrct.py"],
    "paddleocr": [sys.executable, "ocr/pdl.py"],
    "mistral": [sys.executable, "ocr/mistral.py"],
}

CLEANUP_COMMAND: List[str] = [sys.executable, "cleanup.py"]

CLASSIFY_COMMANDS: Dict[str, List[str]] = {
    "tfidf": [sys.executable, "nlp/tfidf.py"],
    "zero-shot": [sys.executable, "nlp/zero_shot.py"],
    "gpt-5-mini": [sys.executable, "nlp/gpt.py"],
}

# For each external program, we’ll pass the previous step’s text on STDIN.
# Your scripts should read from STDIN and write results to STDOUT.
# Example Python snippet for your scripts:
#   import sys
#   text = sys.stdin.read()
#   print(text.upper())

# =============================
# Utilities
# =============================

def run_command(cmd: List[str], input_text: str = "") -> str:
    """Run a shell command, providing input_text on STDIN. Capture stdout/stderr.
       If the command’s executable isn’t found, we return a friendly demo fallback.
    """
    exe = cmd[0]
    if shutil.which(exe) is None and not os.path.exists(exe):
        # Demo fallback — simulate behavior so the UI works out of the box
        return demo_fallback(cmd, input_text)

    try:
        result = subprocess.run(
            cmd,
            input=input_text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        out = result.stdout.decode("utf-8", errors="replace").strip()
        err = result.stderr.decode("utf-8", errors="replace").strip()
        if result.returncode != 0:
            return f"[ERROR {result.returncode}] {err or 'Unknown error'}\n{out}"
        return out or "(no output)"
    except FileNotFoundError:
        return demo_fallback(cmd, input_text)


def demo_fallback(cmd: List[str], input_text: str) -> str:
    """Produce a sample result if no real program is available."""
    label = " ".join(cmd)
    if any(k in label for k in ["pytesseract", "paddleocr", "mistral_ocr", "mistral"]):
        return "DEMO OCR OUTPUT: The quick brown fox jumps over the lazy dog."
    if any(k in label for k in ["ocr_cleanup"]):
        base = input_text or "DEMO OCR OUTPUT: The quick brown fox jumps over the lazy dog."
        cleaned = base.replace("  ", " ").replace("\n", " ")
        return f"DEMO CLEANUP OUTPUT: {cleaned.strip()}"
    if any(k in label for k in ["tfidf", "zero_shot", "zero-shot", "gpt5mini", "gpt-5-mini"]):
        base = (input_text or "The quick brown fox jumps over the lazy dog.").strip()
        return (
            "DEMO CLASSIFICATION OUTPUT:\n"
            f"Input preview: {base[:80]}{'…' if len(base)>80 else ''}\n"
            "Labels: ['animal', 'motion', 'misc']\n"
            "Top label: motion (0.92)"
        )
    return f"[No demo fallback for] {' '.join(cmd)}"

# =============================
# Routes
# =============================

@app.route("/")
def index():
    return render_template("index.html")

# ---- API endpoints ----

@app.post("/upload_file")
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part in request"}), 400

    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No selected file"}), 400

    filename = secure_filename(f.filename)
    file_id = f"{uuid.uuid4().hex}_{filename}"   # unique id
    path = os.path.join(UPLOAD_FOLDER, file_id)
    f.save(path)

    return jsonify({
        "file_id": file_id,        # internal ID to send back later
        "filename": f.filename,    # original name for display
    })

@app.post("/run_ocr")
def run_ocr():
    data = request.get_json(force=True)
    engine = (data.get("engine") or "").lower()
    file_id = data.get("file_id")

    if engine not in OCR_COMMANDS:
        return jsonify({"error": f"Unknown OCR engine: {engine}"}), 400

    if not file_id:
        return jsonify({"error": "No file selected"}), 400

    file_path = os.path.join(UPLOAD_FOLDER, file_id)
    if not os.path.exists(file_path):
        return jsonify({"error": "Uploaded file not found on server"}), 400

    # Pass file path as argument to your OCR script
    cmd = OCR_COMMANDS[engine] + [file_path]
    out = run_command(cmd)
    return jsonify({"output": out})

@app.post("/cleanup")
def cleanup():
    data = request.get_json(force=True)
    enabled = bool(data.get("enabled", False))
    text = data.get("input", "")
    if not enabled:
        # Pass-through without running the cleanup command
        return jsonify({"output": text or "(no input)"})
    out = run_command(CLEANUP_COMMAND, text)
    return jsonify({"output": out})

@app.post("/classify")
def classify():
    data = request.get_json(force=True)
    model = (data.get("model") or "").lower()
    text = data.get("input", "")
    if model not in CLASSIFY_COMMANDS:
        return jsonify({"error": f"Unknown model: {model}"}), 400
    out = run_command(CLASSIFY_COMMANDS[model], text)
    return jsonify({"output": out})

@app.post("/execute_all")
def execute_all():
    data = request.get_json(force=True)
    ocr_choice = (data.get("ocr") or "").lower()
    cleanup_choice = (data.get("cleanup") or "off").lower()
    nlp_choice = (data.get("nlp") or "").lower()
    file_id = data.get("file_id")

    # --- file check ---
    if not file_id:
        return jsonify({"error": "No file selected"}), 400
    file_path = os.path.join(UPLOAD_FOLDER, file_id)
    if not os.path.exists(file_path):
        return jsonify({"error": "Uploaded file not found on server"}), 400

    # 1) OCR
    if ocr_choice not in OCR_COMMANDS:
        return jsonify({"error": f"Unknown OCR engine: {ocr_choice}"}), 400
    ocr_cmd = OCR_COMMANDS[ocr_choice] + [file_path]
    ocr_out = run_command(ocr_cmd)

    # 2) Cleanup (optional)
    if cleanup_choice == "on":
        cleanup_out = run_command(CLEANUP_COMMAND, ocr_out)
    else:
        cleanup_out = ocr_out

    # 3) NLP
    if nlp_choice not in CLASSIFY_COMMANDS:
        return jsonify({"error": f"Unknown NLP model: {nlp_choice}"}), 400
    nlp_out = run_command(CLASSIFY_COMMANDS[nlp_choice], cleanup_out)

    return jsonify({
        "ocr_out": ocr_out,
        "cleanup_out": cleanup_out,
        "nlp_out": nlp_out,
    })


if __name__ == "__main__":
    # Allow overriding host/port via env vars
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port, debug=True)
