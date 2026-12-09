import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(ROOT)

from dotenv import load_dotenv
load_dotenv()

print("Loaded key =", os.getenv("GOOGLE_API_KEY"))

import json
from src.jd_pipeline.jd_utils import extract_text
from src.jd_pipeline.jd_parser import parse_jd

jd_path = r"C:\Users\vigne\Desktop\Python-Lead-Dev.pdf"  

print("\nSTEP 1: Extracting raw text...")
jd_text = extract_text(jd_path)
print("Raw Text Extracted Successfully!\n")

print("STEP 2: Parsing JD with Gemini…")
jd_output = parse_jd(jd_text)

print("\nFINAL STRUCTURED JD OUTPUT")

output_path = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\src\parsed_jd_output(python1).json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(jd_output, f, indent=4, ensure_ascii=False)

print(f"\nJSON saved successfully to: {output_path}")
