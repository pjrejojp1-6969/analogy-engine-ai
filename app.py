"""
AnalogyEngine AI - Explains Complex Concepts Through Your Favorite Hobbies
Flask REST API and web server entry point.
"""

import io
import os
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from analogy_engine import run_analogy_generation
from clarity_metrics import analyze_clarity
from database import (
    delete_analogy,
    delete_mapping,
    get_analogy,
    get_stats,
    init_db,
    list_analogies,
    list_mappings,
    save_analogy,
    toggle_star,
)

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

# Initialize SQLite database on startup
init_db()

SAMPLE_PRESETS = [
    {
        "id": "quantum_cricket",
        "title": "Quantum Superposition",
        "hobby": "Cricket",
        "depth": "balanced",
        "subtitle": "Mystery spin delivery in mid-air",
        "tag": "Physics",
    },
    {
        "id": "blockchain_cooking",
        "title": "Blockchain Consensus & Hashing",
        "hobby": "Cooking",
        "depth": "balanced",
        "subtitle": "Shared recipe ledger across kitchens",
        "tag": "Web3",
    },
    {
        "id": "neural_chess",
        "title": "Neural Network Backpropagation",
        "hobby": "Chess",
        "depth": "exam_ready",
        "subtitle": "Reviewing blunders after a match",
        "tag": "AI / ML",
    },
    {
        "id": "tcp_gaming",
        "title": "TCP 3-Way Handshake & Packet Loss",
        "hobby": "Gaming",
        "depth": "quick_hook",
        "subtitle": "Squad voice-chat sync before drop",
        "tag": "Networking",
    },
]


def _resolve_api_key() -> str:
    """Prefer API key supplied via request header, falling back to server environment variable."""
    header_key = (request.headers.get("X-Gemini-Key") or "").strip()
    if header_key:
        return header_key
    return (os.getenv("GEMINI_API_KEY") or "").strip()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/samples", methods=["GET"])
def api_samples():
    return jsonify({"samples": SAMPLE_PRESETS})


@app.route("/api/stats", methods=["GET"])
def api_stats():
    stats = get_stats()
    stats["server_api_configured"] = bool((os.getenv("GEMINI_API_KEY") or "").strip())
    return jsonify(stats)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    concept = (data.get("concept") or "").strip()
    hobby = (data.get("hobby") or "Cricket").strip()
    depth = (data.get("depth") or "balanced").strip()

    if len(concept) < 3:
        return jsonify({"error": "Please enter a concept (at least 3 characters) to explain."}), 400
    if len(concept) > 4000:
        return jsonify({"error": "Concept input exceeds the 4,000-character limit."}), 400

    api_key = _resolve_api_key()

    try:
        result = run_analogy_generation(
            concept=concept,
            hobby=hobby,
            depth=depth,
            api_key=api_key,
        )
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 502

    metrics = analyze_clarity(result["analogy_story"])

    saved = save_analogy(
        {
            "concept": concept,
            "hobby": hobby,
            "depth": depth,
            "headline": result["headline"],
            "analogy_story": result["analogy_story"],
            "key_takeaways": result["key_takeaways"],
            "limits_of_analogy": result["limits_of_analogy"],
            "quiz_question": result["quiz_question"],
            "mappings": result["mappings"],
            "clarity_score": metrics["clarity_score"],
            "grade_level": metrics["grade_level"],
            "engine": result["engine"],
        }
    )

    saved["clarity_metrics"] = metrics
    return jsonify({"analogy": saved}), 201


@app.route("/api/upload", methods=["POST"])
def api_upload():
    """Extract concept text from an uploaded .txt or .pdf study note."""
    if "file" not in request.files:
        return jsonify({"error": "No file attached."}), 400

    uploaded = request.files["file"]
    filename = (uploaded.filename or "").strip()
    if not filename:
        return jsonify({"error": "Empty filename."}), 400

    ext = os.path.splitext(filename)[1].lower()
    raw_bytes = uploaded.read()

    if ext == ".txt":
        try:
            extracted = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            extracted = raw_bytes.decode("latin-1", errors="ignore")
    elif ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            return jsonify({"error": "PDF support requires pypdf. Run: pip install pypdf"}), 500
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages = [(page.extract_text() or "").strip() for page in reader.pages[:5]]
            extracted = "\n\n".join(p for p in pages if p)
        except Exception as exc:
            return jsonify({"error": f"Could not read PDF file: {exc}"}), 400
    else:
        return jsonify({"error": "Unsupported file type. Upload a .pdf or .txt file."}), 400

    extracted = extracted.strip()
    if not extracted:
        return jsonify({"error": "No selectable text found in the uploaded file."}), 400

    if len(extracted) > 3500:
        extracted = extracted[:3500]

    return jsonify({"text": extracted})


@app.route("/api/analogies", methods=["GET"])
def api_list_analogies():
    search = request.args.get("q", "")
    hobby = request.args.get("hobby", "All")
    starred = request.args.get("starred", "0") == "1"
    items = list_analogies(search=search, hobby=hobby, starred_only=starred)
    return jsonify({"analogies": items})


@app.route("/api/analogies/<int:analogy_id>", methods=["GET"])
def api_get_analogy(analogy_id: int):
    item = get_analogy(analogy_id)
    if not item:
        return jsonify({"error": "Analogy not found."}), 404
    item["clarity_metrics"] = analyze_clarity(item["analogy_story"])
    return jsonify({"analogy": item})


@app.route("/api/analogies/<int:analogy_id>/star", methods=["PATCH"])
def api_toggle_star(analogy_id: int):
    new_state = toggle_star(analogy_id)
    if new_state is None:
        return jsonify({"error": "Analogy not found."}), 404
    return jsonify({"id": analogy_id, "is_starred": new_state})


@app.route("/api/analogies/<int:analogy_id>", methods=["DELETE"])
def api_delete_analogy(analogy_id: int):
    deleted = delete_analogy(analogy_id)
    if not deleted:
        return jsonify({"error": "Analogy not found."}), 404
    return jsonify({"deleted": True, "id": analogy_id})


@app.route("/api/mappings", methods=["GET"])
def api_list_mappings():
    search = request.args.get("q", "")
    hobby = request.args.get("hobby", "All")
    items = list_mappings(search=search, hobby=hobby)
    return jsonify({"mappings": items})


@app.route("/api/mappings/<int:mapping_id>", methods=["DELETE"])
def api_delete_mapping(mapping_id: int):
    deleted = delete_mapping(mapping_id)
    if not deleted:
        return jsonify({"error": "Mapping not found."}), 404
    return jsonify({"deleted": True, "id": mapping_id})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    app.run(host="127.0.0.1", port=port, debug=debug)
