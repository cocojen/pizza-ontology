"""
모순 감지기 테스트

"매운 거 빼주세요 + 할라피뇨 추가" 같은 모순을 감지하는지 테스트한다.
"""

import pytest

from backend.reasoning.contradiction_detector import (
    ContradictionDetector,
    ContradictionType,
    UserPreference,
)
from backend.reasoning.engine import PizzaReasoningEngine


@pytest.fixture(scope="module")
def detector():
    engine = PizzaReasoningEngine()
    return ContradictionDetector(engine)


class TestSpicyContradiction:
    """매운맛 모순 테스트"""

    def test_jalapeno_with_no_spicy(self, detector):
        """'매운 거 빼주세요' + 할라피뇨 → 모순"""
        pref = UserPreference(
            selected_toppings=["JalapenoPepperTopping"],
            exclude_spicy=True,
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) > 0
        assert contradictions[0].type == ContradictionType.SPICINESS

    def test_pepperoni_with_no_spicy(self, detector):
        """'매운 거 빼주세요' + 페퍼로니 → 모순 (페퍼로니는 Hot)"""
        pref = UserPreference(
            selected_toppings=["PepperoniSausageTopping"],
            exclude_spicy=True,
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) > 0

    def test_mushroom_with_no_spicy_is_ok(self, detector):
        """'매운 거 빼주세요' + 버섯 → 모순 없음"""
        pref = UserPreference(
            selected_toppings=["MushroomTopping"],
            exclude_spicy=True,
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) == 0


class TestVegetarianContradiction:
    """채식 모순 테스트"""

    def test_meat_with_vegetarian(self, detector):
        """'채식으로 해주세요' + 페퍼로니 → 모순"""
        pref = UserPreference(
            selected_toppings=["PepperoniSausageTopping"],
            vegetarian=True,
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) > 0
        assert contradictions[0].type == ContradictionType.VEGETARIAN

    def test_fish_with_vegetarian(self, detector):
        """'채식으로 해주세요' + 안초비 → 모순"""
        pref = UserPreference(
            selected_toppings=["AnchoviesTopping"],
            vegetarian=True,
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) > 0

    def test_mushroom_with_vegetarian_is_ok(self, detector):
        """'채식으로 해주세요' + 버섯 → 모순 없음"""
        pref = UserPreference(
            selected_toppings=["MushroomTopping"],
            vegetarian=True,
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) == 0


class TestAllergenContradiction:
    """알러겐 모순 테스트"""

    def test_cheese_with_dairy_allergy(self, detector):
        """'유제품 알러지' + 모짜렐라 → 모순"""
        pref = UserPreference(
            selected_toppings=["MozzarellaTopping"],
            allergen_exclusions=["dairy"],
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) > 0
        assert contradictions[0].type == ContradictionType.ALLERGEN

    def test_prawns_with_shellfish_allergy(self, detector):
        """'갑각류 알러지' + 새우 → 모순"""
        pref = UserPreference(
            selected_toppings=["PrawnsTopping"],
            allergen_exclusions=["shellfish"],
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) > 0

    def test_mushroom_with_dairy_allergy_is_ok(self, detector):
        """'유제품 알러지' + 버섯 → 모순 없음"""
        pref = UserPreference(
            selected_toppings=["MushroomTopping"],
            allergen_exclusions=["dairy"],
        )
        contradictions = detector.detect(pref)
        assert len(contradictions) == 0


class TestMultipleContradictions:
    """복합 모순 테스트"""

    def test_multiple_contradictions(self, detector):
        """여러 모순이 동시에 감지되는지 테스트"""
        pref = UserPreference(
            selected_toppings=["PepperoniSausageTopping", "MozzarellaTopping"],
            vegetarian=True,
            allergen_exclusions=["dairy"],
        )
        contradictions = detector.detect(pref)
        types = {c.type for c in contradictions}
        # 페퍼로니 → 채식 모순, 모짜렐라 → 알러겐 모순
        assert ContradictionType.VEGETARIAN in types
        assert ContradictionType.ALLERGEN in types
