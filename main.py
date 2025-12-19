from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
import os
import uuid
import json
from llm_based_validation import extract_and_validate_passport
from ocr_p import has_any_text
from info_extract import extract_passport_information
from validation import PassportValidator

app = FastAPI(title="Passport OCR", version="1.0.0")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Passport OCR</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f8;
            padding: 40px;
        }
        .container {
            max-width: 900px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0px 2px 10px rgba(0,0,0,0.1);
        }
        h2 {
            margin-bottom: 20px;
        }
        button {
            padding: 10px 18px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        button:disabled {
            background: #9ca3af;
            cursor: not-allowed;
        }
        .loader {
            display: none;
            margin-top: 20px;
        }
        .spinner {
            width: 40px;
            height: 40px;
            border: 5px solid #ddd;
            border-top: 5px solid #2563eb;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .note {
            margin-top: 10px;
            color: #555;
            text-align: center;
        }
    </style>

    <script>
        function showLoader() {
            document.getElementById("submitBtn").disabled = true;
            document.getElementById("loader").style.display = "block";
        }
    </script>
</head>

<body>
    <div class="container">
        <h2>Passport OCR & Validation</h2>

        <form action="/passport/extract" method="post" enctype="multipart/form-data" onsubmit="showLoader()">
            <input type="file" name="file" accept="image/*" required />
            <br><br>
            <button id="submitBtn" type="submit">Upload & Process</button>
        </form>

        <div id="loader" class="loader">
            <div class="spinner"></div>
            <div class="note">Processing passport… please wait</div>
        </div>
    </div>
</body>
</html>
"""


@app.post("/passport/extract", response_class=HTMLResponse)
def extract_passport(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        return HTMLResponse("<h3>❌ Only image files allowed</h3>", status_code=400)

    ext = os.path.splitext(file.filename)[1]
    image_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}{ext}")
    with open(image_path, "wb") as f:
        f.write(file.file.read())

    status, text = has_any_text(image_path)
    if status == "NO":
        return HTMLResponse("<h3>❌ No text detected</h3>", status_code=422)

    extracted_data = extract_passport_information(text)
    # extracted_data = extract_and_validate_passport(text)

    validation_result = PassportValidator.validate_passport(extracted_data)

    extracted_json = json.dumps(extracted_data, indent=4)
    validation_json = json.dumps(validation_result, indent=4)

    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Passport Result</title>
    <style>
        body {{
            font-family: Arial;
            background: #f4f6f8;
            padding: 40px;
        }}
        .container {{
            max-width: 1000px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0px 2px 10px rgba(0,0,0,0.1);
        }}
        .success {{
            color: green;
            font-weight: bold;
        }}
        pre {{
            background: #f9fafb;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        h3 {{
            margin-top: 30px;
        }}
        a {{
            display: inline-block;
            margin-top: 20px;
            text-decoration: none;
            color: #2563eb;
        }}
    </style>
</head>

<body>
    <div class="container">
        <h2 class="success">Passport Processed Successfully</h2>

        <h3>OCR Status</h3>
        <pre>{status}</pre>

        <h3>Extracted Text</h3>
        <pre>{text}</pre>

        <h3>Extracted Data</h3>
        <pre>{extracted_json}</pre>

        <h3>Validation Result</h3>
        <pre>{validation_json}</pre>

        <a href="/">⬅ Upload another image</a>
    </div>
</body>
</html>
"""
