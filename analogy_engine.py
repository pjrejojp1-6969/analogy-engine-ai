"""
Analogy generation engine for AnalogyEngine AI.
Uses Google Gemini API (gemini-2.5-flash) when an API key is provided, and falls back
to a rich hobby-aware offline generator so the app works immediately without API keys.
"""

import json
import re
from typing import Any, Dict, List, Optional

DEPTH_INSTRUCTIONS = {
    "quick_hook": (
        "Keep the analogy punchy, vivid, and beginner-friendly (around a 6th-grade reading level). "
        "Focus on one unforgettable mental picture in 1-2 short paragraphs."
    ),
    "balanced": (
        "Write a clear, engaging analogy in 2 well-structured paragraphs that balances intuitive "
        "storytelling with accurate technical parallels."
    ),
    "exam_ready": (
        "Deliver a thorough, structured analogy suitable for university or interview prep. "
        "Map every core mechanism precisely and highlight where the real-world theory diverges."
    ),
}

HOBBY_VOCAB = {
    "cricket": {
        "arena": "a high-stakes T20 cricket match",
        "actor": "the captain and bowler",
        "resource": "overs and wickets",
        "signal": "fielding signals from the wicketkeeper",
        "goal": "defending the target in the death overs",
    },
    "cooking": {
        "arena": "a bustling restaurant kitchen during dinner rush",
        "actor": "the head chef",
        "resource": "ingredients, heat, and prep time",
        "signal": "tasting the sauce before plating",
        "goal": "serving a balanced signature dish",
    },
    "gaming": {
        "arena": "a competitive Battle Royale squad match",
        "actor": "the in-game leader (IGL)",
        "resource": "loot, shields, and safe-zone positioning",
        "signal": "mini-map pings and squad comms",
        "goal": "securing the final Booyah / Victory",
    },
    "chess": {
        "arena": "a grandmaster chess endgame",
        "actor": "the player calculating three moves ahead",
        "resource": "tempo, center control, and piece activity",
        "signal": "spotting a tactical fork or pin",
        "goal": "forcing a clean checkmate",
    },
    "music": {
        "arena": "a live studio recording session",
        "actor": "the music producer and band",
        "resource": "rhythm, harmony, and track layers",
        "signal": "the metronome click and tempo cues",
        "goal": "mixing a clean, balanced master track",
    },
    "football": {
        "arena": "a championship football match",
        "actor": "the midfield playmaker",
        "resource": "stamina, passing lanes, and possession",
        "signal": "the manager's touchline tactics",
        "goal": "breaking the press and scoring",
    },
}


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    """Parse JSON cleanly even if wrapped in markdown code fences."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


def generate_with_gemini(concept: str, hobby: str, depth: str, api_key: str) -> Dict[str, Any]:
    """Call Google Gemini API (gemini-2.5-flash) to craft a tailored analogy."""
    from google import genai
    from google.genai import types

    depth_guide = DEPTH_INSTRUCTIONS.get(depth, DEPTH_INSTRUCTIONS["balanced"])

    prompt = f"""You are AnalogyEngine AI, an expert educator who explains complex concepts through vivid, accurate analogies tailored to a learner's favorite hobby.

Concept to explain: {concept}
Learner's hobby / interest: {hobby}
Depth mode: {depth_guide}

Return a strictly valid JSON object matching this exact schema:
{{
  "headline": "A catchy, crystal-clear 1-line title connecting the concept to the hobby",
  "analogy_story": "1 to 3 paragraphs explaining the concept purely through the lens of {hobby}.",
  "key_takeaways": ["3 concise bullet points summarizing the core concept"],
  "limits_of_analogy": ["1 to 2 honest points explaining where this analogy breaks down compared to reality"],
  "quiz_question": "One short, fun thought-experiment question using {hobby} to test if the learner understood the concept.",
  "mappings": [
    {{
      "technical_term": "Core technical term or mechanism",
      "hobby_equivalent": "Corresponding element in {hobby}",
      "explanation": "One-sentence explanation of why they match."
    }}
  ]
}}

Rules:
- Provide 3 to 5 accurate concept-to-hobby mappings.
- Keep the tone warm, clever, and crystal clear—never condescending.
- Ensure technical accuracy; never distort the science just to force a joke.
"""

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.5,
        ),
    )

    parsed = _extract_json_object(response.text)
    return {
        "headline": str(parsed.get("headline", f"{concept} Explained via {hobby}")).strip(),
        "analogy_story": str(parsed.get("analogy_story", "")).strip(),
        "key_takeaways": [str(x).strip() for x in parsed.get("key_takeaways", []) if str(x).strip()],
        "limits_of_analogy": [str(x).strip() for x in parsed.get("limits_of_analogy", []) if str(x).strip()],
        "quiz_question": str(parsed.get("quiz_question", "")).strip(),
        "mappings": [
            {
                "technical_term": str(m.get("technical_term", "")).strip(),
                "hobby_equivalent": str(m.get("hobby_equivalent", "")).strip(),
                "explanation": str(m.get("explanation", "")).strip(),
            }
            for m in parsed.get("mappings", [])
            if isinstance(m, dict) and m.get("technical_term") and m.get("hobby_equivalent")
        ],
        "engine": "gemini",
    }


def generate_offline(concept: str, hobby: str, depth: str) -> Dict[str, Any]:
    """Deterministic hobby-aware offline generator so the app is fully demonstrable without an API key."""
    key = hobby.strip().lower()
    vocab = HOBBY_VOCAB.get(
        key,
        {
            "arena": f"a real-world {hobby} session",
            "actor": f"an experienced {hobby} enthusiast",
            "resource": "time, focus, and core tools",
            "signal": "real-time feedback cues",
            "goal": f"mastering {hobby} with consistency",
        },
    )

    headline = f"{concept}: Think of It Like {vocab['arena'].title()}"
    story = (
        f"To understand {concept} without getting lost in textbook jargon, picture {vocab['arena']}. "
        f"At the center of the action is {vocab['actor']}, constantly balancing {vocab['resource']} "
        f"while reacting to {vocab['signal']}. In {concept}, the system follows the exact same logic: "
        f"individual parts coordinate under clear rules so the whole setup stays efficient and predictable.\n\n"
        f"Whenever conditions shift, {vocab['actor']} adjusts strategy on the fly rather than starting "
        f"from scratch—all aimed at {vocab['goal']}. (Tip: Add a free Gemini API key in API Settings "
        f"for deeply customized, domain-specific AI analogies on any topic!)"
    )

    if depth == "quick_hook":
        story = story.split("\n\n")[0]

    mappings = [
        {
            "technical_term": f"Core Mechanism of {concept}",
            "hobby_equivalent": vocab["actor"].title(),
            "explanation": f"Drives the main decision-making and state transitions inside {concept}.",
        },
        {
            "technical_term": "System Constraints",
            "hobby_equivalent": vocab["resource"].title(),
            "explanation": "Defines the limits and trade-offs that the system must optimize.",
        },
        {
            "technical_term": "Feedback Loop",
            "hobby_equivalent": vocab["signal"].title(),
            "explanation": "Provides continuous status updates so errors are corrected quickly.",
        },
        {
            "technical_term": "Target Outcome",
            "hobby_equivalent": vocab["goal"].title(),
            "explanation": "Represents the final stable or optimal state the concept aims to reach.",
        },
    ]

    return {
        "headline": headline,
        "analogy_story": story,
        "key_takeaways": [
            f"{concept} coordinates multiple moving parts using feedback rather than guesswork.",
            f"Just like managing {vocab['resource']}, trade-offs are central to how {concept} works.",
            "Connect your free Gemini API key in API Settings to unlock full AI-powered analogies.",
        ],
        "limits_of_analogy": [
            f"Offline Demo Mode uses a structured {hobby} template; real-world {concept} involves mathematical edge cases not captured here.",
        ],
        "quiz_question": f"In {vocab['arena']}, what would happen to {vocab['goal']} if {vocab['signal']} suddenly stopped working?",
        "mappings": mappings,
        "engine": "offline_fallback",
    }


def run_analogy_generation(
    concept: str,
    hobby: str = "Cricket",
    depth: str = "balanced",
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Route analogy generation through Gemini when an API key is available, else use offline fallback."""
    cleaned_key = (api_key or "").strip()
    if cleaned_key:
        try:
            return generate_with_gemini(concept=concept, hobby=hobby, depth=depth, api_key=cleaned_key)
        except Exception as exc:
            raise RuntimeError(f"Gemini API request failed: {exc}") from exc

    return generate_offline(concept=concept, hobby=hobby, depth=depth)
