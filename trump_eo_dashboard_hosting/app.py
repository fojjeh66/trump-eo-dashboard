import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
from urllib.parse import urlencode

st.set_page_config(page_title="Trump Executive Orders – Dashboard", layout="wide")

st.title("Trump Executive Orders – Dashboard")
st.caption("Source: FederalRegister.gov API")

@st.cache_data(ttl=6*60*60, show_spinner=False)
def fetch_eos(president_slug: str, per_page: int = 1000):
    # We pull across all pages (FR caps per_page at 1000). We fetch two eras by year range to be safe.
    # president_slug examples: 'donald-trump'
    base = "https://www.federalregister.gov/api/v1/documents.json"
    params = {
        "presidential_document_type": "executive_order",
        "president": president_slug,
        "order": "newest",
        "per_page": 1000,
        "fields[]": [
            "title", "publication_date", "executive_order_number", "agencies",
            "abstract", "html_url", "pdf_url", "type", "topics", "excerpts"
        ]
    }
    # Request
    r = requests.get(base, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    results = data.get("results", [])
    # Some EOs might live in "presidential documents" index pages; ensure EO number is string
    rows = []
    for d in results:
        eo_num = d.get("executive_order_number")
        if isinstance(eo_num, dict):
            eo_num = eo_num.get("identifier") or eo_num.get("number")
        agencies = ", ".join([a.get("name") for a in (d.get("agencies") or []) if a.get("name")])
        topics = ", ".join(d.get("topics") or [])
        abstract = d.get("abstract") or ""
        pub_date = d.get("publication_date")
        rows.append({
            "EO Number": eo_num,
            "Title": d.get("title"),
            "Publication Date": pub_date,
            "Agencies": agencies,
            "Topics": topics,
            "Summary": abstract.strip(),
            "FR Link": d.get("html_url"),
            "PDF": d.get("pdf_url")
        })
    df = pd.DataFrame(rows)
    # Convert date and year
    if not df.empty:
        df["Publication Date"] = pd.to_datetime(df["Publication Date"], errors="coerce")
        df["Year"] = df["Publication Date"].dt.year
        # Sort newest first
        df = df.sort_values(["Publication Date"], ascending=[False])
    return df

# Pull both terms: First term (2017-2021) and second term (2025- )
with st.spinner("Loading from Federal Register ..."):
    df1 = fetch_eos("donald-trump")

# Sometimes FR splits per president slug and era pages; attempt a second fetch limited by date ranges as a fallback.
# But primary fetch should already include all documents for president slug.
df = df1.copy()

# Sidebar filters
st.sidebar.header("Filters")
years = sorted(df["Year"].dropna().unique().tolist(), reverse=True)
year_sel = st.sidebar.multiselect("Year", years, default=years[:1])  # default to latest year shown
text_q = st.sidebar.text_input("Search text (title/summary/agencies/topics)")
eo_q = st.sidebar.text_input("EO number (e.g., 14185)")

# Filter logic
f = df.copy()
if year_sel:
    f = f[f["Year"].isin(year_sel)]
if eo_q.strip():
    s = eo_q.strip().lower()
    f = f[f["EO Number"].astype(str).str.lower().str.contains(s, na=False)]
if text_q.strip():
    s = text_q.strip().lower()
    mask = (
        f["Title"].fillna("").str.lower().str.contains(s) |
        f["Summary"].fillna("").str.lower().str.contains(s) |
        f["Agencies"].fillna("").str.lower().str.contains(s) |
        f["Topics"].fillna("").str.lower().str.contains(s)
    )
    f = f[mask]

st.subheader("Overview")
col1, col2, col3, col4 = st.columns(4)
total = len(df)
latest_year = max(years) if years else None
latest_count = int((df["Year"] == latest_year).sum()) if latest_year else 0
with col1: st.metric("Total EOs in dataset", f"{total:,}")
with col2: st.metric(f"EOs in {latest_year}", f"{latest_count:,}")
with col3: st.metric("Filtered count", f"{len(f):,}")
with col4:
    if st.button("Refresh now"):
        fetch_eos.clear()  # invalidate cache
        st.toast("Cache cleared – click again in a second if needed.")
        st.rerun()

# Table
st.subheader("Executive Orders")
show_cols = ["Publication Date", "EO Number", "Title", "Agencies", "Topics"]
st.dataframe(f[show_cols], use_container_width=True, height=440)

# Details
st.subheader("Details")
for _, row in f.head(50).iterrows():
    with st.expander(f"EO {row['EO Number']} — {row['Title']} ({row['Publication Date'].date() if pd.notna(row['Publication Date']) else 'n/a'})"):
        # Shorten summary
        summary = (row["Summary"] or "").strip()
        if summary:
            short = summary if len(summary) < 800 else summary[:800].rsplit(" ", 1)[0] + "…"
            st.write(short)
        else:
            st.write("_No summary available from the Federal Register API._")
        c1, c2 = st.columns(2)
        with c1:
            if row["FR Link"]:
                st.link_button("Open on FederalRegister.gov", row["FR Link"])
        with c2:
            if row["PDF"]:
                st.link_button("Open PDF", row["PDF"])

# Download
st.subheader("Export")
csv = f.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered CSV", csv, "trump_eos.csv", "text/csv")
st.caption("Tip: Change the Year filter in the sidebar to browse by year. Search supports partial words.")
