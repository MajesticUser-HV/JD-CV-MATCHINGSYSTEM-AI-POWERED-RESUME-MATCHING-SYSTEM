import sys
import os


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.CV_pipeline.cv_parser import parse_cv
from src.CV_pipeline.cv_normalize import normalize_cv_data
import json

CV_PATH = r"C:\Users\HP\OneDrive\Desktop\Resume_parser\data\cv\SAROJ+RESUME.pdf"

if __name__ == "__main__":
    print("----- Parsing CV -----\n")
    parsed_cv = parse_cv(CV_PATH)
    
    print("----- Parsed CV JSON -----\n")
    print(json.dumps(parsed_cv, indent=2))

    print("\n----- Normalizing CV -----\n")
    normalized_cv = normalize_cv_data(parsed_cv)
    
    # Save to file
    with open("normalized_cv_output1.json", "w", encoding="utf-8") as f:
        json.dump(normalized_cv, f, indent=2, ensure_ascii=False)

    print("Normalization complete!")
    print("Output saved to: normalized_cv_output.json")

    print("\n----- Normalized CV JSON Preview -----\n")
    print(json.dumps(normalized_cv, indent=2))
