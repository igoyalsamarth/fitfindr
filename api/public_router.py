from fastapi import APIRouter


# Router
router = APIRouter()


@router.get("/health-check", tags=["Public"])
def health_check() -> dict[str, bool | str]:
    return {"success on health check 2": True}
