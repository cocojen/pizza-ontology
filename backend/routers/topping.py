"""토핑 API 라우터"""

from fastapi import APIRouter

from backend.routers.reasoning import get_engine

router = APIRouter(prefix="/api/toppings", tags=["toppings"])


@router.get("")
def get_toppings():
    """전체 토핑 목록 (카테고리별 계층 구조)"""
    engine = get_engine()
    return engine.get_topping_hierarchy()


@router.get("/flat")
def get_toppings_flat():
    """전체 토핑 목록 (평면 리스트)"""
    engine = get_engine()
    hierarchy = engine.get_topping_hierarchy()

    flat = []
    for cat_name, cat_info in hierarchy.items():
        for topping in cat_info["toppings"]:
            topping["category"] = cat_name
            topping["categoryLabel"] = cat_info["label"]
            flat.append(topping)

    return flat
