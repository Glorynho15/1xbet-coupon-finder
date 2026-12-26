import os
import re
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="1xBet Coupon Finder", version="2.0.0")
FRONTEND = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

@app.get("/")
def home():
    return FileResponse(os.path.join(FRONTEND, "index.html"))

@app.get("/styles.css")
def styles():
    return FileResponse(os.path.join(FRONTEND, "styles.css"))

@app.get("/app.js")
def script():
    return FileResponse(os.path.join(FRONTEND, "app.js"))

@app.get("/health")
def health():
    return {"status": "ok", "provider_configured": bool(os.getenv("COUPON_PROVIDER_URL"))}

@app.get("/api/coupon/{coupon_id}")
async def get_coupon(coupon_id: str) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9]{5,20}", coupon_id):
        raise HTTPException(status_code=400, detail="Numéro de coupon invalide.")

    # Adapter contract: configure only an authorized provider/API.
    provider_url = os.getenv("COUPON_PROVIDER_URL")
    provider_key = os.getenv("COUPON_PROVIDER_KEY")
    if not provider_url or not provider_key:
        raise HTTPException(
            status_code=503,
            detail=(
                "La recherche réelle n'est pas encore connectée. "
                "Une API ou un accès officiel autorisé de consultation des coupons est nécessaire."
            ),
        )

    # The provider must document this endpoint and response format.
    # Do not scrape protected pages, reuse browser cookies, or collect 1xBet passwords.
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                provider_url.rstrip("/") + "/coupons/" + coupon_id,
                headers={"Authorization": f"Bearer {provider_key}"},
            )
            response.raise_for_status()
            payload = response.json()
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise HTTPException(status_code=404, detail="Coupon introuvable chez le fournisseur.")
        raise HTTPException(status_code=502, detail="Le fournisseur de données a renvoyé une erreur.")
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=502, detail="Impossible de joindre le fournisseur de données.")

    # Expected provider payload: {"coupon_id":"...", "status":"...", "events":[...]}
    if not isinstance(payload, dict) or not isinstance(payload.get("events"), list):
        raise HTTPException(status_code=502, detail="Format de réponse du fournisseur non reconnu.")
    return {
        "coupon_id": coupon_id,
        "status": payload.get("status", "Trouvé"),
        "events": payload["events"],
        "message": payload.get("message", "Coupon récupéré."),
    }
