"""
모순 감지기 (Contradiction Detector)

사용자의 주문 요청에서 모순을 감지하는 모듈.

학습 포인트:
이것이 온톨로지 추론이 실제로 유용한 대표적 사례다.
"매운 거 빼주세요" + "할라피뇨 추가해주세요"라는 요청이 들어오면,
온톨로지에서 "할라피뇨의 매운맛 = Hot"이라는 사실을 추론하고,
이것이 "매운 것 제외" 요청과 모순된다는 것을 감지한다.

사람은 "할라피뇨가 매운 건 당연한 거 아냐?"라고 생각하지만,
컴퓨터는 이 관계가 명시되어 있어야만 판단할 수 있다.
→ 이것이 온톨로지가 필요한 이유다.
"""

from dataclasses import dataclass, field
from enum import Enum

from backend.reasoning.engine import PizzaReasoningEngine


class ContradictionType(Enum):
    """모순 유형"""
    SPICINESS = "spiciness"       # 매운맛 모순
    VEGETARIAN = "vegetarian"     # 채식 모순
    ALLERGEN = "allergen"         # 알러겐 모순


@dataclass
class Contradiction:
    """감지된 모순 정보"""
    type: ContradictionType
    message: str           # 영어 메시지
    message_ko: str        # 한국어 메시지
    topping: str           # 문제가 되는 토핑
    detail: str = ""       # 추가 설명


@dataclass
class UserPreference:
    """사용자 주문 선호도"""
    selected_toppings: list[str] = field(default_factory=list)
    exclude_spicy: bool = False          # "매운 거 빼주세요"
    exclude_meat: bool = False           # "고기 빼주세요"
    vegetarian: bool = False             # "채식으로 해주세요"
    allergen_exclusions: list[str] = field(default_factory=list)  # 제외할 알러겐


class ContradictionDetector:
    """
    온톨로지 기반 모순 감지기.

    주요 감지 시나리오:
    1. 매운맛 모순: "매운 거 빼" + 할라피뇨/페퍼로니 추가
    2. 채식 모순: "채식으로" + 고기/생선 토핑 추가
    3. 알러겐 모순: "유제품 알러지 있어요" + 모짜렐라 추가
    """

    # 고기/생선 토핑 카테고리 (온톨로지에서 조회 가능하지만 캐싱)
    MEAT_CATEGORIES = {"MeatTopping"}
    FISH_CATEGORIES = {"FishTopping"}

    def __init__(self, engine: PizzaReasoningEngine):
        self.engine = engine

    def detect(self, preference: UserPreference) -> list[Contradiction]:
        """사용자 선호도에서 모순 감지"""
        contradictions = []

        for topping_name in preference.selected_toppings:
            try:
                cls = self.engine.get_class(topping_name)
            except ValueError:
                continue

            # 1. 매운맛 모순
            if preference.exclude_spicy:
                contradictions.extend(
                    self._check_spiciness(topping_name, cls)
                )

            # 2. 채식 모순
            if preference.vegetarian or preference.exclude_meat:
                contradictions.extend(
                    self._check_vegetarian(topping_name, cls)
                )

            # 3. 알러겐 모순
            if preference.allergen_exclusions:
                contradictions.extend(
                    self._check_allergens(topping_name, cls, preference.allergen_exclusions)
                )

        return contradictions

    def _check_spiciness(self, topping_name: str, cls) -> list[Contradiction]:
        """
        매운맛 모순 감지.

        추론 흐름:
        JalapenoPepperTopping → hasSpiciness → Hot
        사용자가 "매운 거 빼주세요" → exclude_spicy = True
        Hot 매운맛 토핑을 선택했으므로 → 모순!
        """
        spiciness = self.engine._get_spiciness_for_class(cls)
        label = self.engine._get_label(cls)

        if spiciness == "Hot":
            return [Contradiction(
                type=ContradictionType.SPICINESS,
                message=f"'{topping_name}' has Hot spiciness, but you requested no spicy toppings",
                message_ko=f"'{label}'은(는) 매운맛(Hot) 토핑인데, 매운 토핑 제외를 요청하셨습니다",
                topping=topping_name,
                detail=f"Inferred spiciness: {spiciness}",
            )]
        return []

    def _check_vegetarian(self, topping_name: str, cls) -> list[Contradiction]:
        """
        채식 모순 감지.

        추론 흐름:
        PepperoniSausageTopping → subClassOf → MeatTopping
        사용자가 "채식으로" → vegetarian = True
        고기 토핑을 선택했으므로 → 모순!
        """
        ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
        label = self.engine._get_label(cls)

        if ancestors & self.MEAT_CATEGORIES:
            return [Contradiction(
                type=ContradictionType.VEGETARIAN,
                message=f"'{topping_name}' is a meat topping, incompatible with vegetarian request",
                message_ko=f"'{label}'은(는) 고기 토핑이라 채식 요청과 모순됩니다",
                topping=topping_name,
                detail="Classified as: MeatTopping",
            )]

        if ancestors & self.FISH_CATEGORIES:
            return [Contradiction(
                type=ContradictionType.VEGETARIAN,
                message=f"'{topping_name}' is a fish/seafood topping, incompatible with vegetarian request",
                message_ko=f"'{label}'은(는) 생선/해산물 토핑이라 채식 요청과 모순됩니다",
                topping=topping_name,
                detail="Classified as: FishTopping",
            )]

        return []

    def _check_allergens(
        self, topping_name: str, cls, exclusions: list[str]
    ) -> list[Contradiction]:
        """
        알러겐 모순 감지.

        추론 흐름:
        MozzarellaTopping → CheeseTopping → hasAllergen → dairy
        사용자가 "유제품 알러지" → allergen_exclusions = ["dairy"]
        유제품 알러겐을 포함하는 토핑 선택 → 모순!
        """
        allergens = self.engine._get_allergens_for_class(cls)
        label = self.engine._get_label(cls)
        contradictions = []

        allergen_labels = {
            "gluten": "글루텐",
            "dairy": "유제품",
            "nut": "견과류",
            "shellfish": "갑각류",
            "fish": "생선",
            "nightshade": "가지과",
        }

        for allergen_name in allergens:
            if allergen_name in exclusions:
                allergen_label = allergen_labels.get(allergen_name, allergen_name)
                contradictions.append(Contradiction(
                    type=ContradictionType.ALLERGEN,
                    message=f"'{topping_name}' contains {allergen_name} allergen, which you want to avoid",
                    message_ko=f"'{label}'은(는) {allergen_label} 알러겐을 포함하는데, 해당 알러겐 제외를 요청하셨습니다",
                    topping=topping_name,
                    detail=f"Contains allergen: {allergen_name}",
                ))

        return contradictions
