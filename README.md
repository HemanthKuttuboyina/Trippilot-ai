# TripPilot AI

Simple, flexible travel & adventure planner built with **Python**.

- **Any country & any duration** — plan for days, months, or years with recommended full-trip and per-stop stays.
- **Ordered route & map** — see where to start, travel time to the next stop, daily plans, and backups if bus/train isn't available.
- **56+ worldwide adventures** — search any adventure, enter your budget in 10 currencies, view certifications & career paths, and save preferred ones.
- **Flights & custom stops** — add your own flights and stops freely.

## Clean Project Structure
```text
trippilot-ai/
├── streamlit_app.py        # 100% Python app entry point
├── app_pages/              # Home, Plan trip, Adventures, My trip
├── trip_engine.py          # Core Python route, weather & adventure engine
├── .streamlit/config.toml  # Emerald brand theme
├── backend/                # Reusable Python algorithms, data, schemas & FastAPI
├── frontend/               # Mobile PWA assets, icons, manifest & privacy policy
├── android/                # Native Android project (Gradle + JDK 17)
├── TripPilotAI-release.aab # Signed Android App Bundle for Google Play Store
├── Dockerfile & render.yaml# Cloud HTTPS deployment config
├── PLAYSTORE_GUIDE.md      # Step-by-step Play Store publishing guide
└── run_app.bat             # One-click Windows launcher
```

## Run locally (Python app)
Double-click `run_app.bat` or run:
```powershell
.\run_app.bat
```
Open **http://localhost:8501**.

## Publish to Google Play Store
1. Deploy this folder to **Render** (`render.yaml` / `Dockerfile`) for a public `https://` URL.
2. Update `start_url` in `android/app/src/main/res/values/strings.xml` to your live `https://` URL (and replace `privacy@yourdomain.com` in `frontend/privacy-policy.html`).
3. Rebuild `TripPilotAI-release.aab` (or use `pwabuilder.com` with your Render URL) and upload it to **Google Play Console**.
4. See [PLAYSTORE_GUIDE.md](PLAYSTORE_GUIDE.md) for the full checklist.
