# Student Performance Analyzer (Pass/Fail)

FastAPI + Streamlit + RandomForest + Docker.

## Run locally
1. Generate data: `python data/generate_synthetic.py`
2. Train model: `python model/train_model.py`
3. API: `uvicorn app.main:app --reload --port 8000`
4. UI: `streamlit run streamlit_app/app.py`

## Docker
`docker compose up --build`
Open http://localhost:8501
