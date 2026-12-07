# AnalogyEngine AI — Concept-to-Hobby Learning Studio

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.0-000000?logo=flask&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite3-003B57?logo=sqlite&logoColor=white)
![Deployment](https://img.shields.io/badge/Deploy-Render-46E3B7?logo=render&logoColor=black)

**AnalogyEngine AI** is a full-stack AI learning studio that explains complex technical, scientific, and academic concepts using vivid analogies tailored to your favorite hobbies—such as explaining *Quantum Superposition* through *Cricket*, *Neural Network Backpropagation* through *Chess*, or *Blockchain Consensus* through *Cooking*.

Built with a modern analytics-dashboard interface, structured LLM generation, objective clarity scoring, PDF/TXT study-note extraction, and persistent relational SQLite storage.

---

## Live Deployment Details

- **Live Web App:** `https://analogy-engine-ai.onrender.com` *(update with your Render URL once deployed)*
- **Repository:** `https://github.com/pjrejojp1-6969/analogy-engine-ai`
- **Hosting Platform:** Render (Free Web Service with `gunicorn`)

---

## Key Features

- **Hobby-Tailored AI Analogies (`gemini-2.5-flash`):** Generates structured analogies containing a catchy headline, narrative explanation, 3–5 concept-to-hobby mappings, key takeaways, honest "where the analogy breaks down" caveats, and a quick comprehension check.
- **3 Explanation Depth Modes:** Switch between **Quick Hook (ELI5)**, **Balanced Story**, and **Exam / Interview Ready**.
- **Built-in Offline Demo Mode:** Automatically falls back to a hobby-aware template engine (Cricket, Cooking, Gaming, Chess, Music, Football, and custom hobbies) so the app works seamlessly even without an API key.
- **PDF & TXT Study-Note Upload:** Upload lecture notes or excerpts (`.pdf` or `.txt`) to extract text and convert dense material into intuitive hobby analogies.
- **Objective Clarity Scoring (`clarity_metrics.py`):** Pure-Python Flesch-Kincaid engine computes a 0–100 **Clarity Score** and reading grade level for every generated analogy.
- **Persistent Library & Mapping Bank:** Search, filter, star, and manage saved analogies alongside a searchable **Concept-to-Hobby Mapping Bank** backed by SQLite.
- **Bring-Your-Own-Key (BYOK) Privacy:** Users can paste their own free Google Gemini API key inside the in-app **API Settings** modal (stored locally in browser `localStorage` and sent via request header).

---

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (ES6) | Analytics-inspired dashboard UI with KPI cards, hobby shortcuts, and modals |
| **Backend** | Python 3 + Flask (`gunicorn` in prod) | REST API endpoints, PDF/TXT text extraction, and static asset serving |
| **Database** | SQLite (`sqlite3`) | Normalized relational tables (`analogies` & `concept_mappings`) with `ON DELETE CASCADE` |
| **AI Engine** | Google Gemini API (`gemini-2.5-flash`) | Structured JSON analogy generation + built-in offline fallback engine |
| **Analytics** | Pure-Python Flesch-Kincaid Engine | Objective readability grade and 0–100 Clarity Score calculation |

---

## Project Structure

```text
analogy-engine-ai/
├── app.py                 # Flask application & REST API routes
├── analogy_engine.py      # Gemini 2.5 Flash integration + offline hobby fallback
├── database.py            # SQLite schema initialization, seeding & CRUD queries
├── clarity_metrics.py     # Pure-Python Flesch-Kincaid clarity scorer
├── requirements.txt       # Python dependencies (Flask, google-genai, pypdf, gunicorn)
├── .env.example           # Environment variable template
├── .gitignore             # Git ignore rules
├── templates/
│   └── index.html         # Single-page dashboard shell
└── static/
    ├── css/
    │   └── style.css      # Analytics dashboard stylesheet
    └── js/
        └── app.js         # Frontend state management & API client
```

---

## Database Schema (SQLite)

The SQLite database (`instance/analogy_engine.db`) is created and seeded automatically on first launch with two relational tables:

1. **`analogies`**: Stores `id`, `concept`, `hobby`, `depth`, `headline`, `analogy_story`, `key_takeaways` (JSON), `limits_of_analogy` (JSON), `quiz_question`, `clarity_score`, `grade_level`, `is_starred`, `engine`, and `created_at`.
2. **`concept_mappings`**: Stores `id`, `analogy_id` (foreign key → `analogies.id` with `ON DELETE CASCADE`), `technical_term`, `hobby_equivalent`, `explanation`, `hobby`, and `created_at`.

---

## REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/generate` | Generates a hobby-tailored analogy, scores clarity, and saves to SQLite |
| `POST` | `/api/upload` | Extracts plain text from an uploaded `.pdf` or `.txt` study note |
| `GET` | `/api/analogies` | Lists saved analogies with optional `?q=`, `?hobby=`, and `?starred=1` filters |
| `GET` | `/api/analogies/<id>` | Fetches a single analogy along with its concept-to-hobby mappings |
| `PATCH` | `/api/analogies/<id>/star` | Toggles the starred/bookmarked state of an analogy |
| `DELETE` | `/api/analogies/<id>` | Deletes an analogy and cascades deletion to its mappings |
| `GET` | `/api/mappings` | Lists all saved technical-term-to-hobby mappings with search filtering |
| `DELETE` | `/api/mappings/<id>` | Removes an individual concept mapping |
| `GET` | `/api/samples` | Returns 1-click sample presets (Cricket, Cooking, Chess, Gaming) |
| `GET` | `/api/stats` | Returns dashboard KPIs (total analogies, mappings, avg clarity, starred count) |

---

## Quick Start (Local Setup)

### 1. Clone the repository & set up a virtual environment
```powershell
git clone https://github.com/pjrejojp1-6969/analogy-engine-ai.git
cd analogy-engine-ai
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure your Gemini API key (Optional)
Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey):
- **Option A (`.env` file):** Copy `.env.example` to `.env` and set `GEMINI_API_KEY=your_key_here`.
- **Option B (In-App Modal):** Open the app and click **API Key** in the top-right corner.
- **Option C (Offline Demo Mode):** Leave the key blank to test all features immediately using the built-in fallback engine.

### 3. Run the application
```powershell
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

---

## Deploying to Render

1. Push the repository to GitHub (make sure `gunicorn==23.0.0` is included in `requirements.txt`).
2. Create a new **Web Service** on [Render](https://dashboard.render.com) connected to your GitHub repo.
3. Configure the service:
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. *(Optional)* Add `GEMINI_API_KEY` under **Environment Variables**.
5. Click **Deploy Web Service** to get your live `.onrender.com` URL.