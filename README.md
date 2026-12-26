# Vikas Drishti – Smart Slum Development Monitoring & Decision Support

This update keeps the existing project modules and adds a role-based login screen, sidebar navigation, improved light/dark theme visibility, and a dedicated Smart Priority Scoring page.

## Intro video and login screen (latest update)

**Flow:** open app → intro screen → click **Play Intro with Sound** → video plays → **Continue to Login** appears → login card (with photo background) → dashboard. **Skip intro** (or `Esc`) is available at any time. The intro plays once per browser tab session.

- Browsers block autoplay with sound, so the intro waits for you to click. **Play Intro with Sound** starts it with audio; **Play without sound** starts it muted; a **Sound on/off** button is shown while it plays.
- The video keeps its 848×476 (16:9) shape, is centred, never cropped or stretched (`object-fit: contain`), and scales down to fit laptop, desktop and phone screens.
- `assets/vikas_intro.mp4` – H.264 video + AAC stereo audio. The music is an original score synthesized for this project (no third-party samples, so there are no licensing restrictions). Your original silent video is kept as `assets/vikas_intro_original_silent_backup.mp4`.
- `assets/login_bg.jpeg` – your neighbourhood photo, used as the full-page background of the login screen behind the login card, under a dark navy overlay. The login card itself keeps its original design. The image is 736×491 px, so it is slightly softened on very large screens; swap in a higher-resolution file with the same name for a sharper result.
- Changed files: `app.py` (login background loader), `assets/style.css` (login card styling), `intro_animation.py` (intro player). Everything else is untouched.

### Troubleshooting missing media
- **No intro video:** make sure `assets/vikas_intro.mp4` exists. If it is missing or broken the app skips straight to the login screen (no crash).
- **Intro does not show again:** it plays once per tab session. Open a new tab or a private window to see it again.
- **No sound:** click **Play Intro with Sound**, check the tab is not muted and the system volume is up.
- **Plain login card without photo:** make sure `assets/login_bg.jpeg` exists. Run `streamlit run app.py` from inside the `Vikas_Drishti` folder so relative paths resolve.

### API keys
Only the optional OpenAI features need a key. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your own key there. `secrets.toml` is git-ignored; never share it.

### Quick start (Windows / VS Code)
1. Right-click the ZIP → **Extract All…**
2. VS Code → **File → Open Folder…** → select `Vikas_Drishti`.
3. Terminal → `python -m venv .venv` then `.venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. `streamlit run app.py` (or double-click `run_app.bat`)


## Included features
- **Role-based login:** Administrator, Government Officer, NGO, Viewer, and Data Analyst demo accounts. The front page includes both Sign in and Create account.
- **Dashboard:** Area ranking and overview metrics.
- **Smart Priority Scoring:** Explainable 0–100 score and Critical / High / Medium / Low classification.
- **Advanced Analytics:** Priority charts and risk distribution.
- **ML Clustering:** K-means grouping of areas using available service indicators.
- **GIS Map:** Location map when the uploaded CSV includes `Latitude` and `Longitude`.
- **AI Recommendations:** Explainable baseline recommendations plus optional live OpenAI-generated area recommendations, photo analysis, conceptual image editing and an indicative budget. Live API features require your own valid key and available API billing/permissions.
- **Early Warning System:** Threshold-based assessment of rainfall, drainage, flood history and heat index. It is not connected to a live weather or government alert feed.
- CSV upload and processed report download.

## Demo logins

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `Admin@123` |
| Administrator | `administrator` | `Admin@123` |
| Viewer | `viewer` | `Viewer@123` |
| NGO | `ngo` | `Ngo@123` |
| Data Analyst | `dataanalyst` | `Analyst@123` |

These local demo accounts are created automatically the first time the login page opens. Existing accounts are never overwritten. These credentials are for classroom/demo use only; remove or change them before public deployment. New self-registered accounts are activated immediately without email verification.

## CSV format

`Area` is required in practice; `Population` and service indicators are supported. Service indicator values should be numeric from 0 (very poor) to 100 (good); the app converts these fixed-scale values to 0–1 (it does not rescale each uploaded dataset relative to its own minimum and maximum). `Crime` is interpreted as severity, so higher values mean greater concern. Optional coordinates: `Latitude`, `Longitude`.

The priority score is calculated from the available indicators in the uploaded dataset. It is a decision-support ranking and should be checked against field observations before funding or emergency decisions.

## Run on Windows

1. Extract the ZIP file.
2. Open the extracted `Vikas_Drishti` folder in VS Code.
3. Open the VS Code terminal in that folder.
4. Create a fresh Python environment and install dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\activate
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

You can also double-click `run_app.bat` after installing the dependencies. Use a fresh environment on your computer rather than copying a virtual environment from another machine, because virtual environments contain machine-specific paths.

## AI development image generation

The AI Recommendations page now includes an image-to-image conceptual development workflow and an editable preliminary budget estimate. The budget calculator works without an API key. To generate an improved concept image, install dependencies and configure an OpenAI API key. The project defaults to OpenAI GPT Image (`gpt-image-1`) for image editing and `gpt-4.1-mini` for photo analysis and dataset recommendations. Model availability depends on your API project and account access.

```bash
pip install -r requirements.txt
```

On the AI Recommendations page, you can paste your API key into the password-style **OpenAI API key** field; it is held only in the current browser session. Alternatively, set `OPENAI_API_KEY` as an environment variable, or add this to `.streamlit/secrets.toml`:

```toml
OPENAI_API_KEY = "your-openai-api-key"
OPENAI_RECOMMENDATION_MODEL = "gpt-4.1-mini"
OPENAI_VISION_MODEL = "gpt-4.1-mini"
OPENAI_IMAGE_MODEL = "gpt-image-1"
```

Open **AI Recommendations**, upload a JPG or PNG photograph of any underdeveloped area, and select **Analyse photograph and prepare recommendations**. AI identifies visible conditions and practical physical improvements, then provides an editable preliminary budget. Select **Generate / retry future development image** to edit the same uploaded photograph into a realistic conceptual future view. Download the generated PNG. The image and budget are conceptual planning aids and must be validated locally.

## New: Cluster-to-scheme and corporator action workflow

- **Interpretable K-means clusters:** the model groups areas using available service indicators. Higher service values indicate better access; Crime is treated as severity. Cluster labels are ordered from the most deprived profile to the relatively better-served profile. The page includes an interactive 3D scatter view, cluster population summaries and a service-score heatmap.
- **Government scheme matching:** the `Scheme & Corporator Action` page links identified gaps to potential pathways under PMAY-U 2.0 (housing), AMRUT 2.0 (water/sewerage), Swachh Bharat Mission–Urban 2.0 (sanitation/wastewater), and DAY-NULM/livelihood convergence when relevant livelihood fields are present. These are data-based leads, not eligibility decisions or guaranteed funding. Confirm current guidelines, State participation, land/tenure conditions, beneficiary eligibility and ULB approval.
- **Ward representative directory:** upload a verified CSV with columns `Area,Ward,Corporator_Name,Email,Phone,Municipal_Body`. A starter file is available at `data/corporator_directory_template.csv`. The application deliberately does not invent corporator names or contact details when no verified mapping is supplied.
- **Corporator notification:** the app creates an area-specific situation report, previews it and allows a text draft download. Actual email sending is enabled only when a verified email and SMTP settings are configured. Set `SMTP_HOST`, `SMTP_PORT` (default 587), `SMTP_USER`, `SMTP_PASSWORD`, and `SMTP_FROM` as environment variables. Delivery attempts are logged in `data/corporator_notification_log.csv`.
- **Single common login:** all roles continue to use the same login page; existing role-based page permissions are retained, with the new action page exposed to relevant operational roles.

### Suggested additional dataset columns

Existing columns continue to work. For more targeted scheme matching, you can optionally add `Livelihood_Gap` and/or `Unemployment_Rate` (0–100, where higher means a larger gap). Use verified ward boundaries and public office contact information in the corporator directory. The sample area names/coordinates are demonstration data and do not identify current elected representatives.

### Official scheme references

- PMAY-U 2.0: https://pmay-urban.gov.in/ (scheme guidance and eligibility are subject to current official rules)
- AMRUT: https://amrut.gov.in/
- Swachh Bharat Mission–Urban: https://swachhbharaturban.gov.in/
- DAY-NULM: https://nulm.gov.in/


## UI refresh (login and application interface)

- **Login:** one common, responsive sign-in page for every role, with new branding, a show/hide password control, and clear validation messages. Authentication and role-based access are unchanged; each role lands on its own dashboard.
- **Interface:** a consistent navy and teal design system (`assets/style.css`) with a redesigned sidebar, KPI cards, tables, charts and light/dark modes. The page-title block and page order are unchanged.
- **Clustering and map:** fixed cluster colours with legends, cluster summary cards, a geographic cluster map (when `Latitude`/`Longitude` exist), an annotated service heatmap, and a GIS map with risk-level layers, switchable base maps, a legend and fullscreen.
- **AI Recommendations:** the "Suggested projects for slum development in India" section was removed. The image workflow, budget estimate and dataset-based recommendations are unchanged.
- **Fix:** the corporator notification text now follows the selected area (previously it kept the first area's text).
- **Requirements:** `streamlit>=1.50.0` and `plotly>=5.24.0` (needed for current Streamlit widths and `scatter_map`).
- **Brand assets:** `assets/vikas_drishti_logo.svg` and `.png` were added; the original `vikas_logo.png` is kept.

## Account and corporator lookup configuration

New self-registered accounts are activated immediately without OTP, email verification, SMTP or Twilio. All new accounts receive the Data Analyst & Viewer role. Older account databases are preserved; Administrator and Government Officer access remains restricted to authorised assignment.

**Corporator public-source search:** Configure `GOOGLE_CSE_API_KEY` and `GOOGLE_CSE_ID` from Google Programmable Search Engine to enable online public-source lookup in the Scheme & Corporator Action page. Search snippets are leads only. Verify representative names and official contact details against an official municipal/election source before saving them.

For deployment, store secrets in the hosting platform's secret manager. Do not commit real credentials. SQLite account data is stored locally in `data/vikas_drishti_accounts.db`; use persistent storage and HTTPS for a deployed multi-user service.

### Updated account roles and image generation

- `Data Analyst` and `Viewer` are now one combined role: `Data Analyst & Viewer`. Existing account rows with either old role are migrated automatically; both previous demo logins now receive the combined role. The combined role keeps the Data Analyst pages and adds the Viewer map access.
- Self-registration now activates accounts immediately without email/SMS verification. New accounts receive `Data Analyst & Viewer`; Administrator and Government Officer remain restricted to authorised assignment.
- AI photo editing uses the current OpenAI GPT Image edit endpoint and defaults to `gpt-image-1`. Set `OPENAI_API_KEY` and optionally `OPENAI_IMAGE_MODEL` in `.streamlit/secrets.toml`. Never paste a real API key into source code or commit it to Git. API use may incur charges.

Example `.streamlit/secrets.toml` (create this file locally; do not upload it publicly):

```toml
OPENAI_API_KEY = "your-real-openai-api-key"
OPENAI_IMAGE_MODEL = "gpt-image-1"
```


## Updated account creation and AI future-view workflow

- The public entry page retains both **Sign in** and **Create account** tabs. Newly created accounts are activated immediately, require no email verification or OTP, and are automatically signed in with the Data Analyst & Viewer role.
- The AI Recommendations page uses OpenAI vision to inspect an uploaded photograph, identify visible infrastructure gaps, recommend practical physical improvements, and build an indicative budget. A separate retryable image-edit step edits the same photograph into a realistic conceptual future-development image. Analysis and budget remain visible even if image generation fails, so users can correct API access and retry image generation without re-running the analysis.
- Configure your own API key in `.streamlit/secrets.toml` (copy `.streamlit/secrets.toml.example`):

  ```toml
  OPENAI_API_KEY = "your-real-api-key"
  OPENAI_VISION_MODEL = "gpt-4.1-mini"
  OPENAI_IMAGE_MODEL = "gpt-image-1"
  ```

  Install dependencies with `python -m pip install -r requirements.txt`. API calls require internet access and an API account with billing/usage available; image and vision calls may incur charges. The ZIP intentionally contains no secret API key.



## API setup and troubleshooting

1. The ZIP does not contain an API key. If a key was previously included in a shared ZIP, revoke it in your OpenAI dashboard and create a replacement.
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste the replacement key into `OPENAI_API_KEY`.
3. Confirm API billing/credits and usage limits are active for the same OpenAI project as the key. A ChatGPT subscription does not include API credits.
4. The default models are `gpt-4.1-mini` for text/vision and `gpt-image-1` for image editing. If your API project does not have access to a model, select a model enabled for that project.
5. Start with the text recommendation button. Then test photo analysis. Test image editing separately because image generation has separate model access and usage charges.

The application can handle API errors and show the returned reason, but no code or ZIP can guarantee that an external provider will accept a key or request. Invalid/revoked keys, billing limits, model permissions, provider outages, network restrictions and safety refusals must be resolved with the API provider or by changing the request.

### NGO / Viewer role (merged) — view-only + dataset upload

- NGO and Viewer are now **one role, shown as `NGO / Viewer`**, using the same login page and identical permissions. Older `NGO`, `Viewer` and `NGO & Viewer` account rows are migrated automatically; the `ngo` and `viewer` demo logins and all self-registered accounts receive this role.
- **Can:** upload a dataset, open every page (Dashboard, Smart Priority Scoring, Advanced Analytics, ML Clustering, GIS Map, AI Recommendations, Scheme & Corporator Action, Early Warning System) and view/download the results, charts, maps and recommendations the app generates.
- **Cannot:** save or replace corporator directory records, send notifications, edit notification drafts, enter Early Warning inputs, use the AI photo/budget/API-key tools, or change any record, setting or existing dataset. Uploading a dataset is session-only and grants no extra permission.
- **Enforcement:** rules live in `backend/permissions.py`. The role is re-read from the account database on every run (a session value cannot elevate it), and the write operations in `backend/corporator_outreach.py` call `require(role, ...)` themselves, so hiding a button is not the only protection. Administrator, Government Officer and Data Analyst permissions are unchanged.
- **Tests:** `python tests/test_ngo_viewer_permissions.py` (run from the project root).

## Intro animation

On first open, `assets/vikas_intro.mp4` plays full screen (muted, once) before the login page, with a
**Skip intro** button (or press Esc). It is implemented in `intro_animation.py` and called from `app.py`
just before `login_page()`. Replace the video by overwriting `assets/vikas_intro.mp4`; delete it to disable the intro.
