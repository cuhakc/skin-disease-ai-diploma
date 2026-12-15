from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/health", summary="Check service health (NFR-03)")
def health(request: Request) -> dict:
    engine = request.app.state.engine
    return {
        "status": "ok",
        "inference": "ready" if engine is not None else "unavailable",
        "model_version": getattr(engine, "model_version", None),
    }
