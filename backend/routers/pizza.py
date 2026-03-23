"""피자 API 라우터"""

from fastapi import APIRouter

from backend.routers.reasoning import get_engine

router = APIRouter(prefix="/api/pizzas", tags=["pizzas"])


@router.get("/named")
def get_named_pizzas():
    """이름 있는 피자 목록 (마르게리타, 나폴리타나 등)"""
    engine = get_engine()
    return engine.get_named_pizzas()
