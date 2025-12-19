import re
from datetime import datetime
from typing import Dict, Any


class PassportValidator:
    DATE_FORMAT = "%d/%m/%Y"

    @staticmethod
    def _parse_date(date_str: str) -> datetime | None:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            return None

    @staticmethod
    def validate_passport(data: Dict[str, Any]) -> Dict[str, Any]:
        errors = {}
        warnings = {}

        # ---------- Passport Number ----------
        if not re.fullmatch(r"[A-Z][0-9]{7}", data.get("passport_number", "")):
            errors["passport_number"] = "Invalid passport number format"

        # ---------- Surname ----------
        if not re.fullmatch(r"[A-Z]+", data.get("surname", "")):
            errors["surname"] = "Surname must contain only uppercase alphabets"

        # ---------- Given Names ----------
        if not re.fullmatch(r"[A-Z ]+", data.get("given_names", "")):
            errors["given_names"] = "Given names must be uppercase alphabetic words"

        # ---------- Nationality ----------
        if data.get("nationality") != "IND":
            errors["nationality"] = "Invalid or unsupported nationality"

        # ---------- Issuing Country ----------
        if data.get("issuing_country") != data.get("nationality"):
            errors["issuing_country"] = "Issuing country does not match nationality"

        # ---------- Gender ----------
        if data.get("gender") not in {"M", "F", "X"}:
            errors["gender"] = "Invalid gender value"

        # ---------- Date of Birth ----------
        dob = PassportValidator._parse_date(data.get("date_of_birth", ""))
        if not dob:
            errors["date_of_birth"] = "Invalid DOB format"
        elif dob >= datetime.now():
            errors["date_of_birth"] = "DOB cannot be in the future"

        # ---------- Date of Expiry ----------
        expiry = PassportValidator._parse_date(data.get("date_of_expiry", ""))
        if not expiry:
            errors["date_of_expiry"] = "Invalid expiry date format"
        elif expiry <= datetime.now():
            errors["date_of_expiry"] = "Passport has expired"

        # ---------- Logical Consistency ----------
        if dob and expiry and dob >= expiry:
            errors["date_logic"] = "DOB must be before expiry date"

        # ---------- Place of Birth (soft validation) ----------
        pob = data.get("place_of_birth", "")
        if len(pob) < 3:
            warnings["place_of_birth"] = "Place of birth looks incomplete"

        # ---------- Final Result ----------
        is_valid = len(errors) == 0

        return {
            "is_valid_passport": is_valid,
            "errors": errors,
            "warnings": warnings,
            "validated_at": datetime.utcnow().isoformat()
        }
    
    def is_valid_passport(passport_number, country_code=None):
        """
        Validates a passport number using country-specific regex patterns.
        If no country_code is provided, it performs a basic, general validation.
        """
        patterns = {
            'IN': r"^[A-Z][1-9]\d\s?\d{4}[1-9]$",
            'US': r"^\b[A-Z0-9]{9}\b$",
            'UK': r"^\b\d{9}\b$",
            'CA': r"^\b[A-Z]{2}\d{6,7}\b$",
        }

        if country_code and country_code in patterns:
            pattern = patterns[country_code]
            # Use re.fullmatch() for exact string match
            if re.fullmatch(pattern, passport_number, re.IGNORECASE): 
                return True
            else:
                return False
        else:
            # Fallback for general alphanumeric check (less accurate)
            return bool(re.fullmatch(r"^[a-zA-Z0-9]{6,30}$", passport_number))

