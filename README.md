# REUSE AI — Integrated University Exhibition MVP

This ZIP combines the available Stage 12 starter with a reconstructed integrated Flask MVP. The earlier Stage 10 source code was not supplied, so this is a fresh integrated implementation based on the agreed project scope, not a byte-for-byte merge of earlier stage packages.

## Features included
- Flask web application and responsive Bootstrap UI
- Multi-image upload with server-side file size/count checks and Pillow content verification
- Random filenames and local image storage
- Optional vision-based material suggestion using OpenAI API
- Human correction and explicit confirmation before generating concepts
- Three product ideas (LLM-generated when configured; otherwise clearly generic fallback concepts)
- MySQL-compatible SQLAlchemy models and `schema_mysql.sql`
- SQLite default for easy first run
- Project history
- Demo mode with explicit simulated-data warning
- Three.js parametric concept previews
- Safety and uncertainty notices

## Not yet included / limitations
- No AI image-generation endpoint yet
- No GLB/GLTF export
- No authentication or multi-user account system
- No PDF report
- No advanced multi-material compatibility scoring
- 3D shapes are illustrative primitives, not engineering designs
- AI API calls require your own key and may incur charges. Check current provider pricing and limits before use.
- No API call or live AI functionality is guaranteed until tested with your own credentials and network.

## Setup (Windows + XAMPP)
1. Install Python 3.11 or newer.
2. Extract this ZIP.
3. Open PowerShell in the extracted `REUSE_AI_COMPLETE_PROJECT` folder.
4. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\\venv\\Scripts\\Activate.ps1
   ```
5. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
6. Copy `.env.example` to `.env`. For first run, leave `DATABASE_URL` blank. The app uses SQLite automatically.
7. Start the app:
   ```powershell
   python app.py
   ```
8. Open `http://127.0.0.1:5000`.

## Use XAMPP MySQL instead
1. Start MySQL in XAMPP.
2. Open phpMyAdmin and import `schema_mysql.sql` (or run its SQL).
3. In `.env`, set:
   `DATABASE_URL=mysql+pymysql://root:@127.0.0.1:3306/reuse_ai`
   Adjust username/password if your XAMPP configuration differs.
4. Restart Flask.

## Enable AI (optional)
1. Add your API key to `.env` as `OPENAI_API_KEY=...`.
2. Keep the key only in `.env`; never put it in HTML/JavaScript or GitHub.
3. Confirm the configured model names are available to your account.
4. Restart Flask.
5. The vision request is made per uploaded image; repeated testing can create API costs.
6. If the key is missing or a call fails, the app falls back to manual material review and generic product concepts. These fallback concepts are not AI-generated.

## Important safety
- A photo cannot establish chemical composition, contamination or safe handling.
- Never handle unknown chemical containers, leaking items, mouldy items, sharp waste or contaminated materials.
- Avoid designs involving heating, melting, solvents, electrical mains, structural loads, food contact or power tools.
- Adult supervision is required for any cutting or workshop activity.
- Cost ranges are illustrative estimates, not verified shop quotations.

## Testing checklist
- [ ] App opens at `/`
- [ ] `/health` returns status ok
- [ ] Upload a valid JPG/PNG/WEBP
- [ ] Reject an invalid or oversized file
- [ ] Correct and confirm each material
- [ ] Confirm exactly three concepts appear
- [ ] Open project history
- [ ] Open each 3D preview
- [ ] Test Demo Mode and verify its simulated-data label
- [ ] Test MySQL only after configuring XAMPP
- [ ] Test live AI only after adding a valid API key and checking billing/limits
