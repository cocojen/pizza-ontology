"""
추론 엔진 테스트

온톨로지 로딩, 채식 분류, 매운맛 분류, 알러겐 추론을 테스트한다.
"""

import pytest

from backend.reasoning.engine import PizzaReasoningEngine


@pytest.fixture(scope="module")
def engine():
    """테스트용 추론 엔진 (모듈 단위 재사용)"""
    return PizzaReasoningEngine()


class TestOntologyLoading:
    """온톨로지 로딩 테스트"""

    def test_ontology_loads(self, engine):
        """온톨로지가 정상적으로 로드되는지 확인"""
        assert engine.onto is not None

    def test_pizza_class_exists(self, engine):
        """Pizza 클래스가 존재하는지 확인"""
        pizza = engine.get_class("Pizza")
        assert pizza is not None

    def test_topping_hierarchy(self, engine):
        """토핑 계층 구조가 올바른지 확인"""
        hierarchy = engine.get_topping_hierarchy()
        assert "CheeseTopping" in hierarchy
        assert "MeatTopping" in hierarchy
        assert "VegetableTopping" in hierarchy

    def test_named_pizzas(self, engine):
        """이름 있는 피자 목록이 있는지 확인"""
        pizzas = engine.get_named_pizzas()
        names = [p["name"] for p in pizzas]
        assert "Margherita" in names
        assert "AmericanHot" in names


class TestVegetarianClassification:
    """채식 피자 분류 테스트"""

    def test_margherita_is_vegetarian(self, engine):
        """마르게리타(모짜렐라+토마토)는 채식이어야 한다"""
        result = engine.classify_pizza(["MozzarellaTopping", "TomatoTopping"])
        assert result["isVegetarian"] is True

    def test_mushroom_pizza_is_vegetarian(self, engine):
        """버섯+올리브+모짜렐라 피자는 채식이어야 한다"""
        result = engine.classify_pizza([
            "MushroomTopping", "OliveTopping", "MozzarellaTopping"
        ])
        assert result["isVegetarian"] is True

    def test_pepperoni_pizza_is_not_vegetarian(self, engine):
        """페퍼로니 피자는 채식이 아니어야 한다"""
        result = engine.classify_pizza([
            "MozzarellaTopping", "TomatoTopping", "PepperoniSausageTopping"
        ])
        assert result["isVegetarian"] is False

    def test_anchovy_pizza_is_not_vegetarian(self, engine):
        """안초비 피자는 채식이 아니어야 한다 (생선)"""
        result = engine.classify_pizza([
            "MozzarellaTopping", "AnchoviesTopping"
        ])
        assert result["isVegetarian"] is False


class TestSpicyClassification:
    """매운 피자 분류 테스트"""

    def test_jalapeno_pizza_is_spicy(self, engine):
        """할라피뇨 피자는 매운 피자여야 한다"""
        result = engine.classify_pizza([
            "MozzarellaTopping", "JalapenoPepperTopping"
        ])
        assert result["isSpicy"] is True

    def test_margherita_is_not_spicy(self, engine):
        """마르게리타는 매운 피자가 아니어야 한다"""
        result = engine.classify_pizza(["MozzarellaTopping", "TomatoTopping"])
        assert result["isSpicy"] is False


class TestAllergenInference:
    """알러겐 추론 테스트"""

    def test_cheese_has_dairy_allergen(self, engine):
        """치즈 토핑이 있으면 유제품 알러겐이 추론되어야 한다"""
        result = engine.classify_pizza(["MozzarellaTopping"])
        allergen_names = [a["name"] for a in result["allergens"]]
        assert "DairyAllergen" in allergen_names

    def test_pizza_always_has_gluten(self, engine):
        """피자는 항상 글루텐 알러겐을 포함해야 한다"""
        result = engine.classify_pizza(["MushroomTopping"])
        allergen_names = [a["name"] for a in result["allergens"]]
        assert "GlutenAllergen" in allergen_names

    def test_prawns_have_shellfish_allergen(self, engine):
        """새우 토핑은 갑각류+생선 알러겐을 포함해야 한다"""
        result = engine.classify_pizza(["PrawnsTopping"])
        allergen_names = [a["name"] for a in result["allergens"]]
        assert "ShellfishAllergen" in allergen_names
        assert "FishAllergen" in allergen_names
