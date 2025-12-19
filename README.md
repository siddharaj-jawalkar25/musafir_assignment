# 📘 Passport OCR & Validation System

A **production-ready Passport OCR pipeline** built using **PaddleOCR and FastAPI** to extract and validate passport details from uploaded images.

This system is designed with **clean architecture**, **rule-based validation**, and a **simple web interface**, making it suitable for **PoCs, client demos, and production foundations**.

---

## 🔍 What This Project Does

- Upload a passport image from a browser
- Extract text using PaddleOCR (Hindi + English)
- Parse MRZ (Machine Readable Zone)
- Extract non-MRZ fields using regex
- Validate passport data using strict rules
- Display structured output and validation results

---

## 🧠 System Architecture

Image Upload (Web UI)

↓

Image Validation

↓

PaddleOCR Text Extraction

↓

Text Normalization

↓

MRZ Parsing + Regex Extraction

↓

Structured Passport Data

↓

Rule-based Validation

↓

Final Output (UI + JSON)


## 📂 Project Structure

passport-ocr/
- main.py # FastAPI app + HTML UI
- ocr_p.py # PaddleOCR text extraction logic
- info_extract.py # MRZ & regex-based passport parsing
- validation.py # Passport validation rules

- uploads/ # Uploaded images (auto-created)
- data/ # Sample images (optional)

- requirements.txt
- README.md

---

## 🚀 Features

- ✅ Hindi + English OCR (PaddleOCR)
- ✅ MRZ-based high-accuracy parsing
- ✅ Regex fallback for missing fields
- ✅ Strict passport validation rules
- ✅ Web UI with loader animation
- ✅ CPU-only (no GPU required)
- ✅ Clean, modular, production-ready code

---

## 🧪 Extracted Passport Fields

- Passport Number  
- Surname  
- Given Names  
- Nationality  
- Gender  
- Date of Birth  
- Date of Expiry  
- Date of Issue  
- Place of Birth  
- Issuing Country  

---

## 🛠️ Tech Stack

| Layer | Technology |
|-----|-----------|
| Backend | FastAPI |
| OCR | PaddleOCR |
| Image Processing | OpenCV |
| Validation | Regex + Rule-based |
| UI | HTML + CSS |
| Language | Python 3.12 |

---

## 📦 Python Dependencies

Create a `requirements.txt` file:

```txt
fastapi
uvicorn
paddleocr
opencv-python
numpy
python-multipart
```
⚠️ PaddleOCR downloads models automatically on first run.

## 🧑‍💻 Environment Setup
1. Create Virtual Environment
``` python -m venv venv ```

2. Activate Environment

3. Install Dependencies
``` pip install -r requirements.txt ```

4. Running the Application
``` uvicorn main:app --reload ```

Server starts at:
``` http://127.0.0.1:8000 ```

## 🌐 Web UI Usage
1. Open browser → http://127.0.0.1:8000
2. Upload a passport image
3. Loader appears while processing
4. View:
    - OCR extracted text
    - Parsed passport fields
    - Validation results

## 🧩 Module Overview

```ocr_p.py```
- Loads image safely
- Runs PaddleOCR
- Returns:
    - "YES", extracted_text
    - "NO", " " if no text found

```info_extract.py```
- Normalizes OCR text
- Detects and parses MRZ lines
- Extracts remaining fields using regex
- Merges MRZ + non-MRZ data

```validation.py```
- Validates:
    - Passport number format
    - Name fields
    - Nationality consistency
    - DOB and expiry logic
- Returns:
    - is_valid_passport
    - errors
    - warnings

```main.py```
- FastAPI entry point
- Handles image upload
- Connects OCR → extraction → validation
- Renders results using HTML


## Results
Input:

![](https://github.com/siddharaj-jawalkar25/musafir_assignment/blob/main/data/kadu.jpg)


Output:

![](https://github.com/siddharaj-jawalkar25/musafir_assignment/blob/main/results/extracted_data.PNG)
![](https://github.com/siddharaj-jawalkar25/musafir_assignment/blob/main/results/Validation_data.PNG)
