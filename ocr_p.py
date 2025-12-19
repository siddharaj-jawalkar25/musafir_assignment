from typing import Tuple
import cv2
import os
import numpy as np
from paddleocr import PaddleOCR

OCR_LANG = "hi"
USE_GPU = False   
os.environ["DISABLE_MODEL_SOURCE_CHECK"] = "False"


ocr_model = PaddleOCR(
    lang=OCR_LANG,
    use_angle_cls=True
)

def _load_image(image_path: str) -> np.ndarray:
    """
    Safely load image from disk.
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Failed to load image: {image_path}")

    return img

def _preprocess_for_ocr(image: np.ndarray) -> np.ndarray:
    """
    IMPORTANT:
    PaddleOCR 3.x expects 3-channel images.
    Do NOT convert to grayscale.
    """
    return image

def has_any_text(image_path: str) -> Tuple[str, str]:
    """
    Returns:
        ("YES", full_text) if text is detected
        ("NO", " ") otherwise
    """
    image = _load_image(image_path)
    image = _preprocess_for_ocr(image)

    results = ocr_model.predict(image)

    extracted_texts = []

    for page in results:
        for text in page.get("rec_texts", []):
            if text.strip():
                extracted_texts.append(text)

    full_text = " ".join(extracted_texts)

    if full_text.strip():
        return "YES", full_text
    return "NO", " "

if __name__ == "__main__":
    image_path = "data/kadu.jpg"

    status, text = has_any_text(image_path)
    print("Did we get text from OCR =", status)
    print("Extracted Text ----")
    print(text)

