# AI Resume Analyzer

Upload a resume, paste a job description, and get a match score, matched and missing skills, and suggestions.

## Run

    pip install -r requirements.txt
    streamlit run app.py

Optional semantic matching (large download):

    pip install sentence-transformers

## How the score works

- 60% share of the job's listed skills found in the resume
- 25% text similarity (TF-IDF, or MiniLM sentence embeddings if enabled)
- 15% presence of Education, Skills, Experience and Projects headings

If no known skill appears in the job description: 75% similarity, 25% headings.

## Limitations

- The score is a heuristic, not a prediction of hiring outcomes or of any real applicant tracking system.
- Skills come from a fixed list in `analyzer.py`; extend it for your field.
- Scanned (image-only) PDFs are not supported.

## Test

    pip install pytest
    pytest
