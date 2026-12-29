import json
import os
from google import genai
from google.genai import types


SCRIPT_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "project_id": {"type": "STRING"},
        "target_duration_sec": {"type": "INTEGER"},
        "tone": {"type": "STRING"},
        "scenes": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "scene_index": {"type": "INTEGER"},
                    "duration_sec": {"type": "INTEGER"},
                    "voiceover_text": {"type": "STRING"},
                    "visual_cue": {"type": "STRING"},
                    "broll_keywords": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"},
                    },
                },
                "required": [
                    "scene_index",
                    "duration_sec",
                    "voiceover_text",
                    "visual_cue",
                    "broll_keywords",
                ],
            },
        },
        "cta_text": {"type": "STRING"},
    },
    "required": ["project_id", "target_duration_sec", "scenes"],
}


def generate_script_json(project_id: str, analysis_json: dict) -> dict:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY belum diatur di GitHub Secrets.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
Anda adalah penulis naskah video pendek (YouTube Shorts / TikTok / Instagram Reels, rasio 9:16).
Ubah analysis_json berikut menjadi script_json terstruktur dengan gaya bahasa Indonesia yang ringkas, hook kuat di 3 detik pertama, dan ritme visual yang jelas.

analysis_json:
{json.dumps(analysis_json, ensure_ascii=False, indent=2)}

Pastikan setiap scene memiliki durasi wajar (3-10 detik), voiceover_text siap dibacakan TTS, visual_cue singkat, dan broll_keywords yang spesifik.
""".strip()

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SCRIPT_SCHEMA,
            temperature=0.5,
        ),
    )

    parsed = json.loads(response.text)
    parsed["project_id"] = project_id
    return parsed
