> **Browser upload edition:** Start with HOSTING_GUIDE.md. The two large datasets are compressed losslessly; run `python backend/restore_data.py` from the project root before starting the backend manually. Render and start-backend.bat do this automatically. Use the new render.yaml, not the legacy deployment commands below.

# Urban Company AI Discovery Engine V13

Revised reference-matched seven-page UI (visual reconstruction from two supplied recordings), separate HTML/CSS/JS frontend and Python FastAPI backend. Only the supplied `Urban_Company_120000_Reviews.csv` is used. All 120,000 distinct review IDs are retained for raw search and ratings; 53,611 distinct texts match the existing research taxonomy. No previous dataset, service catalogue or comparison reviews are included.

## V13 accuracy corrections

This build uses the original seven pages, navigation, page titles, scoring weights, ranking formulas, candidate mappings and original research logic. Corrections affect phrase matching, evidence retrieval, count reconciliation, filtered exports and audit labels. All 120,000 raw review IDs, texts, dates and star ratings are preserved. See TEST_STATUS.md for the before-and-after counts. No human judgments were filled in. Keep this package private.

## Run locally (Windows)
1. Install Python 3.12 (enable Add Python to PATH). Extract this ZIP to a normal folder.
2. Double-click `start-backend.bat` (first run installs dependencies). Wait for Uvicorn startup complete. Check http://localhost:8000/health: `reviews: 53611`.
3. Keep backend open and visit http://localhost:8000/. The old separate frontend launcher is optional. Use Ctrl+F5 if replacing a previous version. Stop old servers first.
4. Visit all seven tabs. Try the suggested research questions; expand the evidence under replies. Dashboard cluster rows expand; Trust & Limits provides a 20-item independent human audit form.

No dataset import, Node.js, API key or database server is needed. The SQLite raw-review store and processed JSON are already built. SQLite avoids loading the entire raw corpus into memory. The BM25 index is built on backend startup. Allow for startup time on lower-resource hosts.

## Privacy

This package contains private review text and exports. The hosted adapter requires password protection on Render; use reviewer and the generated ENGINE_PASSWORD. Share credentials only with authorized evaluators if redistribution is permitted. Local use remains unchanged. The separate synthetic demonstration is not included. See HOSTING_GUIDE.md.

## Rebuild (only if necessary)
From backend: `python scripts/prepare_120k.py /path/to/Urban_Company_120000_Reviews.csv` then `python scripts/build_raw_store.py`. Use the original file supplied by you. Stop the backend before rebuilding. Do not commit original unredacted CSV or secrets.

## Research constraints
Same V10 taxonomy, ten hypotheses, six solution candidates, score formulas, BM25 retrieval, business-rule phrase patterns and 90-day repeat metric definition. The interface has been independently reimplemented to resemble the reference recording; not the original private code. The chatbot uses streamed retrieval and question-specific rule summaries, not a generative model. Short follow-ups can reuse the previous question; not full conversational reasoning. Live Test is deterministic and does not save input. Missing numeric measurements display a dash. Ratings are not text sentiment, review counts are not customer counts, and review-only data cannot establish 90-day retention. No discounts, coupons, memberships, price changes, professional-management changes or automated account actions.

## Validation
Use Trust & Limits to independently label the 20 sample texts (10 predicted relevant and 10 predicted irrelevant; not prevalence-representative). Download labels, run `apply-human-audit.bat`, restart backend. Human validation is not complete. See TEST_STATUS.md and AI_EVIDENCE_LOG.md.
