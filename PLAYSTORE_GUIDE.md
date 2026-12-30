# TripPilot AI — Google Play Store Publishing Guide

Your app is prepared as a production-ready **Progressive Web App (PWA)** packaged with PNG app icons, Service Worker, Privacy Policy, Dockerfile, and Android Digital Asset Links template.

The fastest official way to publish a PWA on the **Google Play Store** is **Trusted Web Activity (TWA)** using **Bubblewrap** (or PWABuilder).

---

## Step 1 — Deploy live on HTTPS
Google Play requires a public **HTTPS** domain.

1. Push this folder (`trippilot-ai`) to a GitHub repository.
2. Deploy on **Render** (using the included `render.yaml` & `Dockerfile`), **Railway**, or **Google Cloud Run**.
3. Verify these live URLs work:
   - `https://YOUR-DOMAIN/` (app loads cleanly)
   - `https://YOUR-DOMAIN/health` (`{"status":"healthy"}`)
   - `https://YOUR-DOMAIN/manifest.json` (valid JSON with PNG icons)
   - `https://YOUR-DOMAIN/privacy` (Privacy Policy page — update contact email inside `frontend/privacy-policy.html` first!)

---

## Step 2 — Generate signed Android App Bundle (`.aab`)

### Option A: PWABuilder (Easiest — no local Android SDK needed)
1. Go to [https://www.pwabuilder.com/](https://www.pwabuilder.com/)
2. Enter your live HTTPS URL (`https://YOUR-DOMAIN/`).
3. Click **Package for Stores → Android → Generate Package**.
4. Set package ID (e.g. `com.trippilot.ai`), app name (`TripPilot AI`), and download the signed `.aab` + signing key + `assetlinks.json`.

### Option B: Bubblewrap CLI (Google's official tool)
Requires **Node.js** and Java/Android SDK:
```bash
npm install -g @bubblewrap/cli
bubblewrap init --manifest https://YOUR-DOMAIN/manifest.json
bubblewrap build
```
This outputs `app-release-bundle.aab` ready for Google Play Console.

---

## Step 3 — Verify `assetlinks.json` (removes the browser URL bar)
1. Copy your **SHA-256 certificate fingerprint** from **Google Play Console → Setup → App integrity → App signing**.
2. Paste it into `frontend/.well-known/assetlinks.json` (replacing `REPLACE_WITH_YOUR_PLAY_APP_SIGNING_SHA256_FINGERPRINT`).
3. Redeploy and confirm `https://YOUR-DOMAIN/.well-known/assetlinks.json` returns your fingerprint.

---

## Step 4 — Publish on Google Play Console
1. Create a Google Play Developer account (one-time fee).
2. Create a new app → upload **`app-release-bundle.aab`** under **Production** (or **Closed Testing** first — required for new personal accounts).
3. Complete the store listing:
   - **Icon:** `frontend/icon-512.png`
   - **Privacy Policy URL:** `https://YOUR-DOMAIN/privacy`
   - **Data safety form:** Optional location used only in-app; no continuous location tracking; local preferences stored on device.
   - **Content rating:** Travel & Navigation
   - **Screenshots:** Take 4–6 phone screenshots (`Home`, `Plan Trip`, `My Trip + Map`, `Stop Detail Modal`, `Adventures`).
4. Before scaling to heavy traffic, replace the in-memory `TRIPS_STORE` with **PostgreSQL + PostGIS** and swap public OSM tile/Nominatim URLs for a production provider with an SLA.
