# AnalogyEngine AI — Concept-to-Hobby Learning Studio

A full-stack web application that explains complex technical, scientific, and academic concepts using vivid analogies tailored to your favorite hobbies (e.g., *Quantum Superposition explained via Cricket*).

## Tech Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Analytics Dashboard UI)
- **Backend:** Python 3 + Flask REST API
- **Database:** SQLite (`analogies` and `concept_mappings` tables with `ON DELETE CASCADE`)
- **AI Engine:** Google Gemini API (`gemini-2.5-flash`) with built-in Offline Demo Fallback
- **Analytics:** Pure-Python Flesch-Kincaid Clarity Score (`clarity_metrics.py`)

## Quick Start

1. **Create a virtual environment & install dependencies**
   ```powershell
   cd analogy-engine-ai
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Add your Gemini API key (Optional)**
   - Copy `.env.example` to `.env` and add `GEMINI_API_KEY=your_key`, **OR**
   - Click **🔑 API Key** inside the app to paste it in your browser, **OR**
   - Leave blank to run in **Offline Demo Mode**.

3. **Run the server**
   ```powershell
   python app.py
   ```
   Open **http://127.0.0.1:5000** in your browser.
