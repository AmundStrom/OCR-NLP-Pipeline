
## Setup

### 1. Create and activate a virtual environment

In the project root folder:

```bash
python -m venv .venv
```

Activate it:

* **Windows (PowerShell / CMD)**
  ```bash
  .venv\Scripts\activate
  ```
* **macOS / Linux**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install Python dependencies

With the virtual environment activated:

```bash
pip install -r requirements.txt
```

### 3. Create your `.env` file

1. Copy `example.env` to `.env`.
2. Open `.env` and replace the placeholder values with your  **actual paths, URLs, and API keys** .

---

## External Dependencies

You’ll also need the following tools installed on your system:

### 1. Tesseract (PyTesseract)

* Install Tesseract:

  [https://github.com/tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract)
* Then, in your `.env` file, set the path to the Tesseract executable, e.g.:

  ```env
  TESSERACT_PATH=path/to/tesseract.exe
  ```

### 2. PaddleOCR

* Install PaddleOCR following the instructions here:

  [https://www.paddlepaddle.org.cn/en/install/quick?docurl=undefined](https://www.paddlepaddle.org.cn/en/install/quick?docurl=undefined)

### 3. Poppler

* Install Poppler for your system:

  [https://github.com/oschwartz10612/poppler-windows](https://github.com/oschwartz10612/poppler-windows)
* Then, in your `.env` file, set the path to the Poppler `bin` folder, e.g.:

  ```env
  POPPLER_PATH=path/to/poppler/Library/bin
  ```

---

## Running the Application

1. Activate the virtual environment in the  **project root** :
   ```bash
   # Windows
   .venv\Scripts\activate

   # macOS / Linux
   source .venv/bin/activate
   ```
2. Change into the `src` folder:
   ```bash
   cd src
   ```
3. Start the app:
   ```bash
   python app.py
   ```
4. Open your browser and go to:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)
