import json
import os
import base64
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

AUTH_URL = "https://device.pcloudy.com"
OBS_URL = "https://observability-backend.pcloudy.com"
ORIGIN = "https://observability-device.pcloudy.com"

ENDPOINTS = {
    "session-details": "/api/observability/sessions/details",
    "session-issues": "/api/observability/sessions/issues",
    "network-analysis": "/api/observability/network/analysis",
    "ui-jank-analysis": "/api/observability/uiinsights/jank/analysis",
    "key-observations": "/api/observability/sessions/key-observations",
    "jank-frame-analysis": "/api/observability/uiinsights/jank/frame-analysis",
    "network-apdex": "/api/observability/network/apdex",
}


def save_json(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def get_token():
    username = os.getenv("PCLOUDY_USERNAME")
    password = os.getenv("PCLOUDY_API_KEY")

    if not username or not password:
        raise RuntimeError("PCLOUDY_USERNAME / PCLOUDY_API_KEY missing")

    credentials = base64.b64encode(
        f"{username}:{password}".encode()
    ).decode()

    request = urllib.request.Request(
        f"{AUTH_URL}/api/access",
        method="GET",
        headers={
            "Authorization": f"Basic {credentials}",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read().decode())

    token = data.get("result", {}).get("token")

    if not token:
        raise RuntimeError("pCloudy token not found in response")

    return token


def call_api(url, token, session_id):
    body = json.dumps({
        "sessionId": session_id
    }).encode()

    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "token": token,
            "Origin": ORIGIN,
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = response.read().decode()
            return {
                "status": response.status,
                "response": json.loads(result) if result else {},
            }

    except urllib.error.HTTPError as e:
        return {
            "status": e.code,
            "response": e.read().decode(),
        }


def collect_observability(session_id, output_dir="observability-results"):
    if not session_id:
        raise ValueError("Appium sessionId is missing")

    token = get_token()
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    summary = {
        "sessionId": session_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "results": {},
    }

    for name, endpoint in ENDPOINTS.items():
        print(f"Calling observability API: {name}")

        result = call_api(
            f"{OBS_URL}{endpoint}",
            token,
            session_id,
        )

        summary["results"][name] = result

        save_json(
            f"{output_dir}/{name}.json",
            result,
        )

    save_json(
        f"{output_dir}/observability-summary.json",
        summary,
    )

    print("Observability API collection completed")

    return summary
