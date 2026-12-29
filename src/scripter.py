import json
import os
import traceback

from gemini_script import generate_script_json
from webhook_client import send_webhook


def _parse_analysis_json(raw_value: str) -> dict:
    if not raw_value:
        return {}
    data = json.loads(raw_value)
    # Jika actions/checkout atau toJson menghasilkan string JSON berlapis
    if isinstance(data, str) and data.strip():
        data = json.loads(data)
    return data if isinstance(data, dict) else {}


def main() -> None:
    project_id = os.getenv("PROJECT_ID", "").strip()
    raw_analysis = os.getenv("ANALYSIS_JSON", "").strip()
    gdrive_folder_id = os.getenv("GDRIVE_FOLDER_ID", "").strip()

    if not project_id:
        raise RuntimeError("PROJECT_ID wajib ada.")

    try:
        analysis_json = _parse_analysis_json(raw_analysis)
        script_json = generate_script_json(
            project_id=project_id,
            analysis_json=analysis_json,
        )

        send_webhook({
            "project_id": project_id,
            "step": "SCRIPTING",
            "status": "SUCCESS",
            "payload": {
                "script_json": script_json,
                "gdrive_folder_id": gdrive_folder_id,
            },
        })
    except Exception as exc:
        err_msg = f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-1000:]}"
        try:
            send_webhook({
                "project_id": project_id,
                "step": "SCRIPTING",
                "status": "FAILED",
                "error_log": err_msg[:1500],
            })
        finally:
            raise


if __name__ == "__main__":
    main()
