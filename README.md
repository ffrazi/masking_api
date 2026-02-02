# Masking API – PII / PHI Data Sanitizer

This repository contains the source code for **Masking API**, a FastAPI-based microservice that detects and masks PII (Personally Identifiable Information) and PHI (Protected Health Information) in uploaded files.  

It supports **PDFs, images, Excel sheets and zipped folders**. It runs entirely in-memory and does **not store any sensitive data** on disk.

Live Demo on Render: **[https://masking-api.onrender.com/docs](https://masking-api.onrender.com/docs)**  

---

## How This Project Was Built

1. **FastAPI App**  
   * Created a Python package `app/` with:
     * `main.py` – FastAPI app instance and route registration
     * `masking.py` – regex-based masking rules
     * `parsers.py` – functions to handle PDF, image, Excel parsing
   * Used `pytesseract` for OCR and `pandas`/`openpyxl` for Excel.

2. **Requirements File**  
   * All Python dependencies listed in `requirements.txt`.

3. **Dockerfile**  
   * Based on `python:3.11-slim`
   * Installs `tesseract-ocr`
   * Copies code into `/app`
   * Installs requirements
   * Exposes port `8000`
   * Starts the server with `uvicorn app.main:app`

   ```dockerfile
   FROM python:3.11-slim
   RUN apt-get update && apt-get install -y tesseract-ocr && rm -rf /var/lib/apt/lists/*
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY app ./app
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
````

4. **Local Testing**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

   Open: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

5. **Containerising**

   ```powershell
   docker build -t masking-api .
   docker run -d -p 8000:8000 masking-api
   ```

6. **Deploying on Render**

   * Created a new repo on GitHub and pushed code.
   * In Render dashboard: New → Web Service → connect repo.
   * Environment: **Docker** (Render reads the Dockerfile automatically).
   * Render builds image, runs container, and exposes a public URL:

     ```
     https://masking-api.onrender.com
     ```

---

## 🗂 Project Structure

```
masking-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app & routes
│   ├── masking.py        # Regex masking rules
│   ├── parsers.py        # PDF/Image/Excel handlers
│
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 🖥 Running Locally

```bash
uvicorn app.main:app --reload
```

Swagger UI at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## Running in Docker

```bash
docker build -t masking-api .
docker run -d -p 8000:8000 masking-api
```

Swagger UI at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## Live API on Render

Swagger UI:
[https://masking-api.onrender.com/docs](https://masking-api.onrender.com/docs)

Example usage:

```bash
curl -X POST \
  -F "file=@FakeTestData.xlsx;type=application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" \
  https://masking-api.onrender.com/mask_folder -o masked_files.zip
```

This returns a ZIP file of masked files.

---

## Using This Service in Other Projects (Pipeline Integration)

You can call the endpoints from Python, JS or any HTTP client. Example in Python:

```python
import requests

url = "https://masking-api.onrender.com/mask"
files = {"file": open("test.pdf", "rb")}
response = requests.post(url, files=files)
with open("masked.pdf", "wb") as f:
    f.write(response.content)
```

For a folder of files zipped:

```python
url = "https://masking-api.onrender.com/mask_folder"
files = {"file": open("myfolder.zip","rb")}
response = requests.post(url, files=files)
with open("masked_files.zip","wb") as f:
    f.write(response.content)
```

Integrate this directly into your main project’s workflow — it behaves as a stateless microservice, masking sensitive data and returning sanitized files without storage.

---

## Notes

* All processing is done in-memory; nothing is written to server disk.
* OCR requires `tesseract-ocr` which is installed in the Dockerfile.
* To adjust or add new masking rules, edit `app/masking.py`.

---

