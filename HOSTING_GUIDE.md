# Hosting-ready corrected V13 — start here

The entire corrected engine is included: seven original pages, losslessly compressed original data files, 120,000 raw review IDs, 89,229 distinct texts and 53,611 analyzed texts. No Vercel, external database, API key or new dataset is required.

## 1. Local setup (optional)
Install Python 3.12 for Windows (enable Add Python to PATH). Extract this ZIP. Inside `uc-v13`, double-click `start-backend.bat`. Once Uvicorn starts, visit http://localhost:8000/ . Do not start the old frontend launcher unless you want the original two-server workflow. Check http://localhost:8000/api/datasets for the correct counts. Close the command window to stop the service.

## 2. GitHub
Use https://github.com/new to create a private repository named urban-company-ai-engine. Initialize it with a README if needed to expose the Add file menu. Open Code > Add file > Upload files. In Windows Explorer, open the extracted uc-v13 folder, select all contents (Ctrl+A), and drag them into the upload area. Do not use the file picker for folders. Commit directly to main. Verify render.yaml, backend and frontend are at the repository root. All included files are under 25 MiB. The two large data files are included as .gz archives and automatically restored and checksum-verified by Render. Do not manually unpack these archives before uploading. Keep the repository private and do not add an unredacted original CSV.

## 3. Render
Sign in at https://dashboard.render.com/ with GitHub. Choose New > Blueprint, connect the private repository, select main, and use render.yaml. Review the service and confirm the Free instance if offered. Apply/deploy the Blueprint. Render will build and start one Python service and give you an HTTPS onrender.com URL. No Vercel needed.

If Blueprint is unavailable, create a Web Service manually:
- Runtime: Python; root directory: leave blank; branch: main.
- Build command: `python backend/restore_data.py && pip install -r backend/requirements.txt`
- Start command: `cd backend && python -m uvicorn hosted:app --host 0.0.0.0 --port $PORT`
- Health check: `/health`; instance: Free if available.
- Environment: `PYTHON_VERSION=3.12.10`, `ENGINE_USERNAME=reviewer`, `ENGINE_PASSWORD` = choose a strong unique password (do not commit it).

## 4. Sign in and check
The supplied corrected README restricts real review text to private use. The Blueprint generates ENGINE_PASSWORD automatically. Find it in Render's service Environment settings. Open the deployed URL and sign in with username `reviewer` and that generated password. Share credentials separately only with authorized evaluators if you have permission to redistribute the reviews. Do not embed passwords in the URL or deck. A private GitHub repository alone does not secure a hosted website. All web pages and APIs require authentication when hosted with the password; only the health check is public. The local launcher does not require a password by default.

Open the deployed `/api/datasets` endpoint after login and verify total=120000, uc_raw=120000, uc_analyzed=53611. Visit all seven tabs. Try asking a question, searching raw evidence, exporting a filtered set, and Live Test. Then place the actual HTTPS URL in slide 2. Do not use localhost in the submission.

## 5. PPT reconciliation
Raw IDs 120,000; repeated text 30,771; distinct texts 89,229; excluded no signal 35,618; retained 53,611. Booking & availability 12,750 (23.8%); service quality 10,428 (19.5%); provider trust 9,002 (16.8%); support & refunds 8,304 (15.5%); app & payment 5,607 (10.5%); pricing & transparency 4,600 (8.6%). H5 possible barriers 10,171; H6 7; H2 121; H3 326. Weekend Planner score 58.35, Service Discovery 55.03, Post-Service Care 55.84. Counts verified from corrected engine, not overwritten to match slides. Survey responses and proposed experiment figures are separate and not verified by this engine.

Render free hosting may sleep after inactivity and has resource limits. Local tests do not guarantee cloud memory or concurrency performance. See logs if startup fails. No deployment or billing was performed on your behalf. Confirm data-sharing permission before exposing the real review corpus to any third party. The synthetic public demo mentioned in the original documentation is not in this ZIP.
