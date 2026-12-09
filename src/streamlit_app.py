# import sys
# import os
# import streamlit as st
# import tempfile

# ROOT = os.path.abspath(os.path.dirname(__file__))
# sys.path.append(ROOT)

# from src.jd_pipeline.jd_parser import parse_jd
# from src.jd_pipeline.jd_utils import extract_text
# from src.matching.jd_to_cv_matcher import match_jd_to_cvs
# from src.CV_pipeline.cv_parser import parse_cv
# from src.CV_pipeline.cv_normalize import normalize_cv_data
# from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
# from src.index_builder import VectorStore
# from src.feedback.feedback_store import _save_feedback


# st.set_page_config(page_title="JD → CV Matcher", layout="wide")
# st.title("JD → CV Matching System")

# # Upload inputs
# jd_file = st.file_uploader("Upload Job Description (PDF)", type=["pdf"])
# cv_files = st.file_uploader(
#     "Upload CV PDFs (multiple)",
#     type=["pdf"],
#     accept_multiple_files=True
# )

# if st.button("Run Matching"):
#     if not jd_file or not cv_files:
#         st.error("Please upload both JD and CVs")
#         st.stop()

#     # JD
#     with st.spinner("Processing JD..."):
#         jd_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
#         jd_temp.write(jd_file.read())
#         jd_temp.close()

#         jd_text = extract_text(jd_temp.name)
#         jd_json = parse_jd(jd_text)

#     st.success("JD parsed successfully")

#     # CVs 
#     store = VectorStore(embedding_size=768, class_name="CV")
#     all_cv_names = []

#     with st.spinner("Processing CVs..."):
#         for idx, cv in enumerate(cv_files, start=1):
#             all_cv_names.append(cv.name)

#             cv_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
#             cv_temp.write(cv.read())
#             cv_temp.close()

#             parsed = parse_cv(cv_temp.name)
            
#             if parsed.get("error"):
#                 st.warning(f"Skipped invalid CV: {cv.name}")
#                 continue
            
#             normalized = normalize_cv_data(parsed)

#             text = build_embedding_text(normalized)
#             embedding = get_cv_embedding(text)

#             store.add_item(
#                 embedding,
#                 meta={
#                     "cv_id": f"cv_{idx}",
#                     "name": normalized.get("name", cv.name),
#                     "skills": normalized.get("skills", []),
#                     "experience_years": normalized.get("experience_years", 0),
#                     "education": normalized.get("education", []),
#                     "location": normalized.get("location", ""),
#                     "work_mode": normalized.get("work_mode", ""),
#                 }
#             )

#     st.success("CVs indexed")

#     #MATCHING 
#     with st.spinner("Matching CVs..."):
#         results = match_jd_to_cvs(jd_json, top_k=20)

#     # BUCKETS
#     shortlisted = [r for r in results if r.get("decision") == "SHORTLIST"]
#     review = [r for r in results if r.get("decision") == "REVIEW"]
#     rejected = [r for r in results if r.get("decision") == "REJECT"]

#     # SUMMARY 
#     st.subheader("Filtering Summary")

#     col1, col2, col3 = st.columns(3)
#     col1.metric("SHORTLISTED", len(shortlisted))
#     col2.metric("REVIEW", len(review))
#     col3.metric("REJECTED", len(rejected))

#     # REJECTED 
#     if rejected:
#         st.subheader("Rejected CVs")

#         for r in rejected:
#             with st.expander(f"{r['name']} — {r.get('final_score', r.get('score', 0))}%"):

#                 st.markdown("**Decision:** REJECTED")

#                 st.markdown("**Matched Skills**")
#                 st.write(r.get("matched_skills", []))

#                 st.markdown("**Missing Skills**")
#                 st.write(r.get("missing_skills", []))

#                 exp = r.get("experience", {})
#                 st.markdown("**Experience**")
#                 st.write(
#                     f"Required {exp.get('required', 0)} yrs | "
#                     f"Candidate {exp.get('candidate', 0)} yrs | "
#                     f"Matched: {'YES' if exp.get('matched') else 'NO'}"
#                 )

#                 if r.get("rejection_reason"):
#                     st.error(f"Reason: {r['rejection_reason']}")

#     # SHORTLIST 
#     if shortlisted:
#         st.subheader("Shortlisted CVs")

#         for r in shortlisted:
#             with st.expander(f"{r['name']} — {r.get('final_score', r.get('score'))}%"):

#                 st.markdown("**Decision:** SHORTLIST")

#                 st.markdown("**Matched Skills**")
#                 st.write(r.get("matched_skills", []))

#                 st.markdown("**Missing Skills**")
#                 st.write(r.get("missing_skills", []))

#                 exp = r.get("experience", {})
#                 st.markdown("**Experience**")
#                 st.write(
#                     f"Required {exp.get('required', 0)} yrs | "
#                     f"Candidate {exp.get('candidate', 0)} yrs | "
#                     f"Matched: {'YES' if exp.get('matched') else 'NO'}"
#                 )

#                 st.markdown("### Feedback")

#                 col1, col2 = st.columns(2)

#                 with col1:
#                     decision = st.radio(
#                         "Decision",
#                         ["ACCEPT", "REJECT"],
#                         key=f"decision_{r['name']}"
#                     )

#                 with col2:
#                     rating = st.slider(
#                         "Rating",
#                         1, 5, 3,
#                         key=f"rating_{r['name']}"
#                     )

#                 comment = st.text_area(
#                     "Comment (optional)",
#                     key=f"comment_{r['name']}"
#                 )

#                 if st.button(f"Save Feedback – {r['name']}"):
#                     _save_feedback(
#                         cv_name=r["name"],
#                         decision=decision,
#                         rating=rating,
#                         comment=comment,
#                         final_score=r.get("final_score"),
#                         jd_title=jd_json.get("job_title")
#                     )
#                     st.success("Feedback saved successfully")

#     # REVIEW 
#     if review:
#         st.subheader("Review Candidates")

#         for r in review:
#             with st.expander(f"{r['name']} — {r.get('final_score', r.get('score'))}%"):

#                 st.markdown("**Decision:** REVIEW")

#                 st.markdown("**Matched Skills**")
#                 st.write(r.get("matched_skills", []))

#                 st.markdown("**Missing Skills**")
#                 st.write(r.get("missing_skills", []))

#                 exp = r.get("experience", {})
#                 st.markdown("**Experience**")
#                 st.write(
#                     f"Required {exp.get('required', 0)} yrs | "
#                     f"Candidate {exp.get('candidate', 0)} yrs | "
#                     f"Matched: {'YES' if exp.get('matched') else 'NO'}"
#                 )

#     if not shortlisted and not review and not rejected:
#         st.warning("No CVs processed.")

#     st.success("Done")



# import sys
# import os
# import streamlit as st
# import tempfile

# ROOT = os.path.abspath(os.path.dirname(__file__))
# sys.path.append(ROOT)

# from src.jd_pipeline.jd_parser import parse_jd
# from src.jd_pipeline.jd_utils import extract_text
# from src.matching.jd_to_cv_matcher import match_jd_to_cvs
# from src.CV_pipeline.cv_parser import parse_cv
# from src.CV_pipeline.cv_normalize import normalize_cv_data
# from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
# from src.index_builder import VectorStore
# from src.feedback.feedback_store import add_feedback


# if "results" not in st.session_state:
#     st.session_state.results = None


# def render_feedback_block(r, jd_json):
#     with st.form(key=f"feedback_form_{r['name']}"):

#         st.markdown("### Feedback")

#         col1, col2 = st.columns(2)

#         with col1:
#             decision = st.radio(
#                 "Decision",
#                 ["ACCEPT", "REJECT"],
#                 index=1
#             )

#         with col2:
#             rating = st.slider("Rating", 1, 5, 3)

#         comment = st.text_area("Comment (optional)")

#         submitted = st.form_submit_button("Submit Feedback")

#         if submitted:
#             add_feedback(
#                 jd_id=jd_json.get("job_title", "unknown_jd"),
#                 cv_id=r.get("metadata", {}).get("cv_id", ""),
#                 candidate_name=r["name"],
#                 decision=decision,
#                 final_score=r.get("final_score", 0),
#                 rating=rating,
#                 comment=comment
#             )
#             st.success("Feedback saved successfully")


# st.set_page_config(page_title="JD → CV Matcher", layout="wide")
# st.title("JD → CV Matching System")

# jd_file = st.file_uploader("Upload Job Description (PDF)", type=["pdf"])
# cv_files = st.file_uploader("Upload CV PDFs (multiple)", type=["pdf"], accept_multiple_files=True)

# if st.button("Run Matching"):
#     if not jd_file or not cv_files:
#         st.error("Please upload both JD and CVs")
#         st.stop()

#     with st.spinner("Processing JD..."):
#         jd_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
#         jd_temp.write(jd_file.read())
#         jd_temp.close()

#         jd_text = extract_text(jd_temp.name)
#         jd_json = parse_jd(jd_text)

#     store = VectorStore(embedding_size=768, class_name="CV")

#     with st.spinner("Processing CVs..."):
#         for idx, cv in enumerate(cv_files, start=1):
#             cv_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
#             cv_temp.write(cv.read())
#             cv_temp.close()

#             parsed = parse_cv(cv_temp.name)
#             if parsed.get("error"):
#                 continue

#             normalized = normalize_cv_data(parsed)

#             embedding = get_cv_embedding(build_embedding_text(normalized))

#             store.add_item(
#                 embedding,
#                 meta={
#                     "cv_id": f"cv_{idx}",
#                     "name": normalized.get("name", cv.name),
#                     "skills": normalized.get("skills", []),
#                     "experience_years": normalized.get("experience_years", 0),
#                 }
#             )

#     st.session_state.results = match_jd_to_cvs(jd_json, top_k=20)


# if st.session_state.results:
#     results = st.session_state.results

#     shortlisted = [r for r in results if r["decision"] == "SHORTLIST"]
#     review = [r for r in results if r["decision"] == "REVIEW"]
#     rejected = [r for r in results if r["decision"] == "REJECT"]

#     st.subheader("Filtering Summary")
#     c1, c2, c3 = st.columns(3)
#     c1.metric("SHORTLISTED", len(shortlisted))
#     c2.metric("REVIEW", len(review))
#     c3.metric("REJECTED", len(rejected))

#     for section, title in [(shortlisted, "Shortlisted CVs"),
#                            (review, "Review CVs"),
#                            (rejected, "Rejected CVs")]:

#         if section:
#             st.subheader(title)
#             for r in section:
#                 with st.expander(f"{r['name']} — {r.get('final_score', 0)}%"):
#                     st.write("Matched Skills:", r.get("matched_skills", []))
#                     st.write("Missing Skills:", r.get("missing_skills", []))
#                     st.write("Experience:", r.get("experience", {}))
#                     st.caption(
#                         f"Computed Experience: {r.get('metadata', {}).get('experience_years')} years"
#                     )
#                     render_feedback_block(r, jd_json)



import sys
import os
import streamlit as st
import tempfile

ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.append(ROOT)

from src.jd_pipeline.jd_parser import parse_jd
from src.jd_pipeline.jd_utils import extract_text
from src.matching.jd_to_cv_matcher import match_jd_to_cvs
from src.CV_pipeline.cv_parser import parse_cv
from src.CV_pipeline.cv_normalize import normalize_cv_data
from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
from src.index_builder import VectorStore
from src.feedback.feedback_store import add_feedback


# SESSION STATE 
if "results" not in st.session_state:
    st.session_state.results = None

if "jd_json" not in st.session_state:
    st.session_state.jd_json = None


# FEEDBACK UI 
def render_feedback_block(r, jd_json):
    with st.form(key=f"feedback_form_{r['name']}"):
        st.markdown("### Feedback")

        decision = st.radio(
            "Decision",
            ["ACCEPT", "REJECT"],
            index=1
        )

        rating = st.slider("Rating", 1, 5, 3)
        comment = st.text_area("Comment (optional)")

        submitted = st.form_submit_button("Submit Feedback")

        if submitted:
            add_feedback(
                jd_id=jd_json.get("job_title", "unknown_jd"),
                cv_id=r.get("metadata", {}).get("cv_id", ""),
                candidate_name=r["name"],
                decision=decision,
                final_score=r.get("final_score", 0),
                rating=rating,
                comment=comment
            )
            st.success("Feedback saved successfully")


# UI 
st.set_page_config(page_title="JD → CV Matcher", layout="wide")
st.title("JD → CV Matching System")

jd_file = st.file_uploader("Upload Job Description (PDF)", type=["pdf"])
cv_files = st.file_uploader(
    "Upload CV PDFs (multiple)",
    type=["pdf"],
    accept_multiple_files=True
)

if st.button("Run Matching"):
    if not jd_file or not cv_files:
        st.error("Please upload both JD and CVs")
        st.stop()

    # JD
    with st.spinner("Processing JD..."):
        jd_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        jd_temp.write(jd_file.read())
        jd_temp.close()

        jd_text = extract_text(jd_temp.name)
        st.session_state.jd_json = parse_jd(jd_text)

    # CVs
    store = VectorStore(embedding_size=768, class_name="CV")

    with st.spinner("Processing CVs..."):
        for idx, cv in enumerate(cv_files, start=1):
            cv_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            cv_temp.write(cv.read())
            cv_temp.close()

            parsed = parse_cv(cv_temp.name)
            if parsed.get("error"):
                continue

            normalized = normalize_cv_data(parsed)
            embedding = get_cv_embedding(build_embedding_text(normalized))

            store.add_item(
                embedding,
                meta={
                    "cv_id": f"cv_{idx}",
                    "name": normalized.get("name", cv.name),
                    "skills": normalized.get("skills", []),
                    "experience_years": normalized.get("experience_years", 0),
                }
            )

    st.session_state.results = match_jd_to_cvs(
        st.session_state.jd_json, top_k=20
    )


# RESULTS RENDER 
if st.session_state.results:
    results = st.session_state.results

    shortlisted = [r for r in results if r["decision"] == "SHORTLIST"]
    review = [r for r in results if r["decision"] == "REVIEW"]
    rejected = [r for r in results if r["decision"] == "REJECT"]

    st.subheader("Filtering Summary")
    c1, c2, c3 = st.columns(3)
    c1.metric("SHORTLISTED", len(shortlisted))
    c2.metric("REVIEW", len(review))
    c3.metric("REJECTED", len(rejected))

    for section, title in [
        (shortlisted, "Shortlisted CVs"),
        (review, "Review CVs"),
        (rejected, "Rejected CVs"),
    ]:
        if section:
            st.subheader(title)
            for r in section:
                with st.expander(f"{r['name']} — {r.get('final_score', 0)}%"):
                    st.write("Matched Skills:", r.get("matched_skills", []))
                    st.write("Missing Skills:", r.get("missing_skills", []))
                    st.write("Experience:", r.get("experience", {}))
                    st.caption(
                        f"Computed Experience: {r.get('metadata', {}).get('experience_years')} years"
                    )
                    render_feedback_block(r, st.session_state.jd_json)
