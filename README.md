# AI Resume Analyzer

https://ai-resume-analyzer-awkvswcu3aubipyjkqx7s7.streamlit.app/

Upload a resume, paste a job description, and get a match score, matched and missing skills, and suggestions.

<img width="959" height="568" alt="image" src="https://github.com/user-attachments/assets/000e5641-9562-465e-95f3-92bf99dcfd86" />



## Run

    pip install -r requirements.txt
    streamlit run app.py

Optional semantic matching (large download):

    pip install sentence-transformers

## REST API

    uvicorn api:app --reload

Open http://127.0.0.1:8000/docs to try it.

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Check the server is running |
| POST | /analyze | Score resume text against a job description |
| GET | /history | Last 10 results |

## Database

Scores and matched and missing skills are saved in a local SQLite file, `history.db`. Resume text is not saved. There are no user accounts, so run it locally only.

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

    pytest

GitHub Actions runs the tests on every push.
