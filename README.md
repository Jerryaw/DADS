# 🕸️ SET50 Stakeholder Social Network

An interactive **social network visualization** mapping the **50 listed companies
of the SET50 index** (Stock Exchange of Thailand) to their **major shareholders**.

Shared institutional and family holders — Thai NVDR, the Social Security Office,
the Ministry of Finance, Charoen Pokphand, Central Group, PTT, SCG — link the
companies into a single connected graph, revealing ownership clusters and the
most systemically connected stakeholders.

![type](https://img.shields.io/badge/SET50-50_companies-3182bd) ![edges](https://img.shields.io/badge/ownership_links-250-e6550d)

## Features
- **Interactive force-directed network** (pyvis) — drag, zoom, hover for details.
- Company nodes colored by **SET industry group**; shareholder nodes sized by how
  many SET50 companies they hold (red = systemic hubs holding ≥3 companies).
- **Filters**: industry group, shareholder type, minimum stake %, "shared holders
  only" backbone view, and focus-on-a-single-shareholder.
- **Rankings**: most connected shareholders, largest single stakes, companies with
  the most major holders.
- **Data tab** with CSV download.

## Run locally
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Then open http://localhost:8501.

## Project structure
```
streamlit_app.py          # the Streamlit app (entry point)
requirements.txt
data/
  build_dataset.py        # regenerates the CSVs below
  companies.csv           # 50 SET50 companies (ticker, name, sector)
  edges.csv               # company -> shareholder, approx stake %
  shareholders.csv        # distinct shareholders, # companies held, type
```
Edit `data/build_dataset.py` and run `python data/build_dataset.py` to refresh.

## Deploy to Streamlit Community Cloud (free, public URL)

You need a **GitHub account** and a **Streamlit Community Cloud account** (sign in
with GitHub at https://share.streamlit.io — free).

### 1. Push this folder to a GitHub repo
This project is already a local git repo with an initial commit. Create an empty
repo on GitHub named e.g. `set50-stakeholder-network` (do **not** add a README),
then:

```bash
# with the GitHub CLI (gh):
gh repo create set50-stakeholder-network --public --source=. --remote=origin --push

# — or — manually:
git remote add origin https://github.com/<YOUR_USERNAME>/set50-stakeholder-network.git
git branch -M main
git push -u origin main
```

### 2. Deploy on Streamlit Community Cloud
1. Go to **https://share.streamlit.io** and sign in with GitHub.
2. Click **"Create app" → "Deploy a public app from GitHub"**.
3. Fill in:
   - **Repository**: `<YOUR_USERNAME>/set50-stakeholder-network`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app.py`
4. Click **Deploy**. First build takes ~2 minutes while it installs
   `requirements.txt`.
5. You'll get a public URL like
   `https://<your-app>.streamlit.app` — share that as your submission.

> Tip: Streamlit auto-redeploys on every `git push` to `main`.

## ⚠️ Data disclaimer
This is a **curated, illustrative** dataset built for a visualization exercise.
The company list approximates the SET50 index and the shareholder links reflect
**publicly known ownership patterns** (e.g. the Ministry of Finance controls
PTT/AOT, Charoen Pokphand controls CPALL/CPF/TRUE, Thai NVDR and the Social
Security Office appear across most large caps). **Exact stake percentages are
approximate and the "as of" date varies by company.** For production use, replace
the CSVs with live filings from the SET / SETSMART major-shareholder disclosures.
