import os
import json
from datetime import datetime
from ocr_p import has_any_text
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# ------------------ CONFIG ------------------ #
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

MODEL_NAME = "gemini-flash-lite-latest"  # fast, cheap, accurate
TEMPERATURE = 0.0               # deterministic output
# -------------------------------------------- #


def extract_and_validate_passport(ocr_text: str):
    """
    Sends OCR text to Gemini and returns parsed JSON response.
    Raises exception if output is invalid.
    """
    
    PROMPT_TEMPLATE = f"""
    You are an expert document intelligence system specialized in Indian passports.

    You are given raw OCR text extracted from a passport image.
    The OCR text may contain noise, broken words, mixed languages (English + Hindi),
    incorrect spellings, and line breaks.

    TASK:
    1. Extract structured passport information.

    OUTPUT REQUIREMENTS (STRICT):
    - Return ONLY valid JSON.
    - Return ONE JSON objects in an array.
    - Do NOT add explanations or extra text.

    --------------------
    JSON OBJECT 1: PASSPORT_DATA
    --------------------
    return a JSON having these keys - "passport_number","surname","given_names","nationality","issuing_country","date_of_birth","gender","place_of_birth","date_of_issue","date_of_expiry","all_hindi_words"

    Rules:
    - Use null if field not confidently found
    - Normalize dates to ISO format
    - Do NOT hallucinate

    OCR TEXT:
    {ocr_text.strip()}
    """
    genai.configure(api_key=api_key)

    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        generation_config={
            "temperature": TEMPERATURE,
            "response_mime_type": "application/json",
        },
    )

    response = model.generate_content(
        PROMPT_TEMPLATE.format(ocr_text=ocr_text.strip())
    )

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as e:
        raise ValueError("LLM did not return valid JSON") from e

    # Basic safety check
    if not isinstance(result, list) :
        raise ValueError("Unexpected JSON structure from LLM")

    return {
        "passport_data": result[0],
    }


# ------------------ EXAMPLE USAGE ------------------ #
if __name__ == "__main__":

    # status, text = has_any_text("data/kadu.jpg")
    text = """भारत गणरCVरTCTUBLIC OFINDIA Cई4 / Type कोड/ Code राष्ट्रीयता / Nallonality पासपोर्ट न./ Passport No. P IND भारतीय / INDIAN AE178751 उपनाम/Surname KADU
दिया गया नाम/ Given Name(s) SHREYAS SANJAY जन्मतिथि / Date of Birth लिंग / Sex 07/06/1996 M जन्म स्थान/ Place of Birth ARVI,MAHARASHTRA ansst jo aoel
d/llla e कac ale NAGPUR जारी करने की तिथि/ Dat of Isue 07/08/2025 w8s समाति की तिथि/ Date of Expiry 06/08/2035 P<INDKADU<<SHREYAS<SANJAY<<<<<<<<<<<<<<
<<<<< AE178751<1IND9606070M35080681065558547025<98"""

    output = extract_and_validate_passport(text)

    print(json.dumps(output, indent=2))



