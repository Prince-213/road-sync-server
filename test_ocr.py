import sys
import os
from utils.ocr import extract_text_from_image, validate_document_data

""" hello """

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_ocr.py <image_path> [person_name]")
        sys.exit(1)

    image_path = sys.argv[1]
    person_name = sys.argv[2] if len(sys.argv) > 2 else "Test User"

    if not os.path.exists(image_path):
        print(f"Error: File not found at {image_path}")
        sys.exit(1)

    print(f"--- Testing OCR for: {image_path} ---")
    
    try:
        with open(image_path, "rb") as f:
            image_bytes = f.read()
        
        # 1. Extract raw text
        print("\n[Raw Extracted Text]")
        print("-" * 20)
        text = extract_text_from_image(image_bytes)
        if text.strip():
            # Use repr() or encode/decode with replace to avoid terminal errors
            print(text.encode(sys.stdout.encoding, errors='replace').decode(sys.stdout.encoding))
        else:
            print("(No text detected)")
        print("-" * 20)

        # 2. Run validation logic
        print(f"\n[Validation Result for Name: '{person_name}']")
        is_validated, message = validate_document_data(image_bytes, person_name)
        print(f"Status: {'PASSED' if is_validated else 'FAILED'}")
        print(f"Message: {message}")

    except Exception as e:
        print(f"An error occurred during testing: {e}")

if __name__ == "__main__":
    main()
