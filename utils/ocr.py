# utils/ocr.py

import pytesseract
from PIL import Image, ImageOps
import re
from datetime import datetime
from rapidfuzz import fuzz
from dateutil.parser import parse as parse_date
import io
import re

def extract_text_from_image(image_bytes: bytes) -> str:
    """Extracts text from an image byte stream using pytesseract with preprocessing."""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        
        # 1. Grayscale for better OCR accuracy
        image = ImageOps.grayscale(image)
        
        # 2. Resizing (upscaling) can help with small text
        width, height = image.size
        # upscale by 2x if small
        if width < 1000 or height < 1000:
             image = image.resize((width * 2, height * 2), Image.Resampling.LANCZOS)

        # 3. Use Page Segmentation Mode 6 (single uniform block of text)
        # and Engine Mode 3 (standard)
        custom_config = r'--psm 6 --oem 3'
        text = pytesseract.image_to_string(image, config=custom_config)
        
        return text
    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""

def find_expiry_date(text: str):
    """
    Searches for dates in the text and finds the one most likely to be an expiry date.
    Returns the year if found, otherwise None.
    """
    # Look for patterns like DD/MM/YYYY, DD-MM-YYYY, YYYY/MM/DD, etc.
    date_patterns = [
        r'\d{1,2}[/-]\d{1,2}[/-]\d{4}',
        r'\d{4}[/-]\d{1,2}[/-]\d{1,2}',
        r'[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4}', # January 1, 2025
        r'\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}',  # 1 January 2025
    ]
    
    found_dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            try:
                dt = parse_date(match, fuzzy=True)
                found_dates.append(dt)
            except:
                continue
    
    if not found_dates:
        return None
    
    # Usually the expiry date is the furthest in the future
    return max(found_dates).year

def match_name(extracted_text: str, target_name: str) -> bool:
    """
    Checks if the target name exists in the extracted text using fuzzy matching.
    """
    # Normalize text: lowercase and remove extra whitespace
    normalized_text = " ".join(extracted_text.lower().split())
    normalized_target = target_name.lower().strip()
    
    # We check if the target name is a substring or close to a substring
    # Using partial_ratio for better matching when the text contains other info
    ratio = fuzz.partial_ratio(normalized_target, normalized_text)
    
    # A threshold of 80 is usually safe for OCR inaccuracies
    return ratio >= 80

def find_expiry_year(text: str):
    """
    Advanced filter to find all 4-digit years and pick the most likely expiry year.
    Returns the year as int, or None.
    """
    # Find all 4-digit numbers that look like years (2020-2035)
    year_pattern = r'\b(202[0-9]|203[0-9])\b'
    years = re.findall(year_pattern, text)
    
    if not years:
        return None
        
    # Convert to ints and filter
    valid_years = [int(y) for y in years]
    
    # Typically, the expiry date is the furthest future date mentioned
    return max(valid_years)

def match_name_fuzzy(extracted_text: str, target_name: str) -> bool:
    """
    Checks if target_name exists in extracted_text using fuzzy matching.
    """
    normalized_text = " ".join(extracted_text.lower().split())
    normalized_target = target_name.lower().strip()
    
    # Check for partial matches with a threshold of 50%
    score = fuzz.partial_ratio(normalized_target, normalized_text)
    print(f"DEBUG: Fuzzy match score for '{target_name}': {score}")
    return score >= 50

def validate_document_data(image_bytes: bytes, person_name: str = None, verify_name: bool = True):
    """
    Validates the document using advanced local filtering.
    Checks for name match (optional) and expiry year >= 2025.
    Returns: (is_validated, message)
    """
    text = extract_text_from_image(image_bytes)
    if not text.strip():
        return False, "Could not extract text from document"

    print(f"DEBUG: Extracted text from OCR:\n{text}")
    
    # 1. Advanced Name Filtering (Optional)
    if verify_name and person_name:
        if not match_name_fuzzy(text, person_name):
            return False, f"Name '{person_name}' not found on document (Fuzzy match failed)"
    
    # 2. Advanced Year Filtering
    expiry_year = find_expiry_year(text)
    if not expiry_year:
        return False, "Could not find a valid expiry year on the document"
    
    if expiry_year < 2025:
        return False, f"Document has expired (Year: {expiry_year}, required >= 2025)"
    
    msg = f"Validated locally. Expiry Year: {expiry_year}"
    if verify_name:
        msg = f"Validated locally. Name matched, Expiry Year: {expiry_year}"
        
    return True, msg
