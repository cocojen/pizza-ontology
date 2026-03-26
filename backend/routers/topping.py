"""토핑 API 라우터"""

from fastapi import APIRouter, Depends, Query

from backend.dependencies import get_engine
from backend.reasoning.engine import PizzaReasoningEngine

router = APIRouter(prefix="/api/toppings", tags=["toppings"])


@router.get("")
def get_toppings(
    lang: str = Query("en", pattern="^(en|ko)$"),
    engine: PizzaReasoningEngine = Depends(get_engine),
):
    """전체 토핑 목록 (카테고리별 계층 구조)"""
    return engine.get_topping_hierarchy(lang=lang)


@router.get("/flat")
def get_toppings_flat(
    lang: str = Query("en", pattern="^(en|ko)$"),
    engine: PizzaReasoningEngine = Depends(get_engine),
):
    """전체 토핑 목록 (평면 리스트)"""
    hierarchy = engine.get_topping_hierarchy(lang=lang)

    flat = []
    for cat_name, cat_info in hierarchy.items():
        for topping in cat_info["toppings"]:
            topping["category"] = cat_name
            topping["categoryLabel"] = cat_info["label"]
            flat.append(topping)

    return flat
