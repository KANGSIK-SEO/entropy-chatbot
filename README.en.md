# ArtGuard — Art Forgery Risk Check Service

A FastAPI web service that analyzes a work's photos together with its provenance records to
present forgery risk signals, analysis limitations, and next verification steps.
It does not determine authenticity from photos alone, and does not replace professional appraisal.

## Key Features

- Upload 1–6 photos (full view, signature, back of the piece, etc.)
- Enter artist, title, year of creation, materials, and ownership history
- `gpt-5.6-sol` analysis of full-resolution images
- A practice mode that checks data completeness when no API key is present
- A report with a risk score, supporting observations, limitations, and recommended actions
- Image format/count/size validation and automated tests

## Running Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000> in your browser. To use real AI analysis, set your own key in
`OPENAI_API_KEY` in `.env`. Do not commit `.env` to Git.

## 3-Person GitHub Collaboration

- `KANGSIK-SEO`: Upload API, security validation, final merges
- `toolofuture`: Multimodal risk analysis engine
- `kangsik10`: Artwork registration and analysis report UI

Design is agreed upon in Discussions, and work proceeds via per-feature branches and Pull Requests.

## Caution

Results are informational only, for education and preliminary screening. For transactions, insurance,
or legal judgments, a certified appraiser's physical review, and pigment/fiber/UV/infrared testing
where necessary, should also be carried out.
