import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(ROOT)

import json
from src.jd_pipeline.jd_utils import extract_text
from src.jd_pipeline.jd_parser import parse_jd
from src.jd_pipeline.jd_embedding import generate_jd_embedding
from src.index_builder import VectorStore
from src.index_search import VectorSearch
from src.filters import apply_all_filters


sample_jd_path = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\src\data\sample_jds\sample-job-description.pdf"

print("\n Extracting JD text...")
raw_text = extract_text(sample_jd_path)
print(" Text extracted")


# 2. Parse JD into JSON
print("\n Parsing JD with Gemini...")
jd_data = parse_jd(raw_text)
print(" JD parsed")
print("Job Title:", jd_data.get("job_title"))
if not jd_data.get("sections") and not jd_data.get("job_title"):
    print("JD parsing failed due to Gemini rate limit or error.")
    print("Stopping test. Try again after quota resets.")
    exit()

# 3. Generate embedding
print("\n Embedding JD...")
embedding = generate_jd_embedding(jd_data)
print(" Embedding size:", len(embedding))
if not embedding:
    print(" Embedding failed — Probably due to empty JD or Gemini quota exceed.")
    print("Stopping test. Try again after quota resets.")
    exit()


print("\n Creating vector store & adding entry...")
store = VectorStore(
    embedding_size=len(embedding),
    index_path="vector_store/faiss.index",
    metadata_path="vector_store/metadata.json"
)

store.add_item(
    embedding,
    meta={
        "id": "jd_test_001",
        "job_title": jd_data.get("job_title", ""),
        "raw_json": jd_data,
        "location": "bangalore",
        "experience_years": 2,
        "education": ["btech"],
        "skills": ["python", "django"]
    }
)

store.save()
print("✓ Added JD to vector DB")
print("Total items:", store.count())

# 5. Search (semantic search)
print("\n Searching top matches...")
searcher = VectorSearch(
    index_path="vector_store/faiss.index",
    metadata_path="vector_store/metadata.json"
)

results = searcher.search(embedding, top_k=5)
print("✓ Search completed")
print(json.dumps(results, indent=4))

# 6. Apply filters
print("\n Applying filters...")

filtered = apply_all_filters(
    results,
    location=["bangalore"],
    min_exp=1,
    max_exp=4,
    required_degrees=["btech"],
    required_skills=["python"],
    min_skill_match_percent=20
)

print("Filters applied")
print("Filtered Results:")
print(json.dumps(filtered, indent=4))

print("\nFULL PIPELINE SUCCESSFULLY TESTED!")
