import re
from datetime import datetime
from typing import Dict, List, Optional
from ocr_p import has_any_text


def normalize_text(text: str) -> str:
    text = text.upper()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_mrz_date(yy_mm_dd: str) -> Optional[str]:
    """
    MRZ date format: YYMMDD
    Rule:
      - If YY <= current_year % 100 → 20YY
      - Else → 19YY
    """
    if not yy_mm_dd or len(yy_mm_dd) != 6 or not yy_mm_dd.isdigit():
        return None

    yy = int(yy_mm_dd[0:2])
    mm = int(yy_mm_dd[2:4])
    dd = int(yy_mm_dd[4:6])

    current_yy = (datetime.now().year % 100)+10
    year = 2000 + yy if yy <= current_yy else 1900 + yy

    try:
        return datetime(year, mm, dd).strftime("%d/%m/%Y")
    except ValueError:
        return None


def extract_mrz_lines(text: str) -> Optional[List[str]]:
    compact = text.replace(" ", "")

    matches = re.findall(r"P<[A-Z0-9<]{80,}", compact)
    if not matches:
        return None

    mrz = matches[0]

    if len(mrz) >= 88:
        return [mrz[:44], mrz[44:88]]

    return None


def parse_mrz(mrz_lines: List[str]) -> Dict[str, str]:
    line1, line2 = mrz_lines

    issuing_country = line1[2:5]

    surname, given = line1[5:].split("<<", 1)
    surname = surname.replace("<", "")
    given_names = given.replace("<", " ").strip()

    passport_number = line2[0:9].replace("<", "")
    nationality = line2[10:13]

    dob = parse_mrz_date(line2[13:19])
    gender = line2[20]
    expiry = parse_mrz_date(line2[21:27])

    return {
        "passport_number": passport_number,
        "surname": surname,
        "given_names": given_names,
        "nationality": nationality,
        "date_of_birth": dob,
        "gender": gender,
        "date_of_expiry": expiry,
        "issuing_country": issuing_country
    }

def extract_non_mrz_fields(text: str) -> Dict[str, str]:
    fields = {}

    patterns = {
        "date_of_issue": r"DATE\s*O?F?\s*I?SS?UE[:\-]?\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})",
        "place_of_birth": r"PLACE\s*O?F?\s*BIRTH[:\-]?\s*([A-Z ,]{3,40})"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            fields[key] = match.group(1).strip()

    print("---------",fields)
    return fields

def merge_passport_data(mrz_data: Dict[str, str],
                        regex_data: Dict[str, str]) -> Dict[str, str]:
    final = mrz_data.copy()
    final.update(regex_data)
    return final


def extract_passport_information(ocr_text: str) -> Dict[str, str]:
    text = normalize_text(ocr_text)

    mrz_lines = extract_mrz_lines(text)
    if not mrz_lines:
        raise ValueError("MRZ not detected – check OCR quality")

    mrz_data = parse_mrz(mrz_lines)
    regex_data = extract_non_mrz_fields(text)

    return merge_passport_data(mrz_data, regex_data)


if __name__ == "__main__":
    OCR_TEXT = """
    भारत गणरCVरTCTUBLIC OFINDIA Cई4 / Type कोड/ Code राष्ट्रीयता / Nallonality पासपोर्ट न./ Passport No. P IND भारतीय / INDIAN AE178751 उपनाम/Surname KADU
दिया गया नाम/ Given Name(s) SHREYAS SANJAY जन्मतिथि / Date of Birth लिंग / Sex 07/06/1996 M जन्म स्थान/ Place of Birth ARVI,MAHARASHTRA ansst jo aoel
d/llla e कac ale NAGPUR जारी करने की तिथि/ Dat of Isue 07/08/2025 w8s समाति की तिथि/ Date of Expiry 06/08/2035 P<INDKADU<<SHREYAS<SANJAY<<<<<<<<<<<<<<
<<<<< AE178751<1IND9606070M35080681065558547025<98
    """
    status, text = has_any_text("data/kadu.jpg")
    print("---------", text)
    result = extract_passport_information(text)
    print(result)

