# Trump Executive Orders – Dashboard

A Streamlit app that pulls Trump executive orders from FederalRegister.gov and summarizes them with filters and CSV export.

## Quick deploy — Streamlit Community Cloud (fastest)
1) Push these files to a **public GitHub repo** (root):
   - `app.py`
   - `requirements.txt`
2) Go to https://share.streamlit.io/ (Streamlit Community Cloud) → **New app**.
3) Select your repo, branch, and `app.py` as the app file → **Deploy**.

No secrets needed. The app fetches directly from the Federal Register API.

## Alternative deploy — Render.com
1) Create a **New Web Service** and connect your repo.
2) **Runtime**: Python
3) **Build Command**: `pip install -r requirements.txt`
4) **Start Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5) Deploy.

## Alternative deploy — Railway.app
1) Create a new project from your GitHub repo.
2) Add a **Service** → Python.
3) **Start Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
4) Deploy.

## Local dev
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Notes
- The app caches results for 6 hours. Use **Refresh now** to clear cache on demand.
- If FederalRegister.gov is briefly unavailable, try again in a few minutes.
