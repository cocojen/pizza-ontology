"""피자 API 라우터"""

from fastapi import APIRouter, Depends, Query

from backend.dependencies import get_engine
from backend.reasoning.engine import PizzaReasoningEngine

router = APIRouter(prefix="/api/pizzas", tags=["pizzas"])


@router.get("/named")
def get_named_pizzas(
    lang: str = Query("en", pattern="^(en|ko)$"),
    engine: PizzaReasoningEngine = Depends(get_engine),
):
    """이름 있는 피자 목록 (마르게리타, 나폴리타나 등)"""
    return engine.get_named_pizzas(lang=lang)
