"""
온톨로지 상수 정의

피자 온톨로지에서 사용하는 클래스명, 알러겐 매핑 등
코드 전반에 흩어져 있던 매직 스트링을 한 곳에서 관리한다.
"""

# ── 온톨로지 클래스명 ──

PIZZA_CLASS = "Pizza"
TOPPING_CLASS = "PizzaTopping"
NAMED_PIZZA_CLASS = "NamedPizza"

# ── Defined Classes (추론 대상) ──
# equivalentClass가 정의된 피자 클래스들.
# 추론기가 이 클래스들의 조건을 인스턴스에 대조하여 자동 분류한다.

DEFINED_PIZZA_CLASSES = {
    "VegetarianPizza",
    "SpicyPizza",
    "CheeseyPizza",
    "MeatyPizza",
}

# ── 추론 결과에서 제외할 기본 타입 ──
# 모든 피자 인스턴스가 가지는 범용 타입 (사용자에게 보여줄 필요 없음)

EXCLUDED_INFERRED_TYPES = {"Pizza", "Thing", "NamedPizza", "Food"}

# ── 토핑 카테고리 ──

# 채식 토핑으로 분류되는 상위 카테고리
VEGETARIAN_TOPPING_CATEGORIES = {
    "CheeseTopping",
    "VegetableTopping",
    "FruitTopping",
    "NutTopping",
    "HerbSpiceTopping",
    "SauceTopping",
    "PepperTopping",
}

# 비채식 카테고리
MEAT_CATEGORIES = {"MeatTopping"}
FISH_CATEGORIES = {"FishTopping"}

# ── 알러겐 매핑 ──
# 온톨로지의 알러겐 클래스 → 사용자 표시용 라벨

ALLERGEN_MAP: dict[str, dict[str, str]] = {
    "gluten": {"name": "GlutenAllergen", "label": "글루텐"},
    "dairy": {"name": "DairyAllergen", "label": "유제품"},
    "nut": {"name": "NutAllergen", "label": "견과류"},
    "shellfish": {"name": "ShellfishAllergen", "label": "갑각류"},
    "fish": {"name": "FishAllergen", "label": "생선"},
    "nightshade": {"name": "NightshadeAllergen", "label": "가지과"},
}

# 알러겐 ID → 한국어 라벨 매핑 (모순 감지 등에서 사용)
ALLERGEN_LABELS: dict[str, str] = {
    key: info["label"] for key, info in ALLERGEN_MAP.items()
}
