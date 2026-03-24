"""
피자 온톨로지 추론 엔진

owlready2 + rdflib를 사용하여 TTL 온톨로지를 로드하고
HermiT 추론기를 실행하는 핵심 모듈.

학습 포인트:
- owlready2는 TTL을 직접 로드하지 못해서, rdflib로 TTL → RDF/XML 변환이 필요하다.
- sync_reasoner()를 호출하면 HermiT가 OWL 공리를 분석하여 새로운 사실을 추론한다.
- Open World Assumption: "명시하지 않은 것은 거짓이 아니라 미지"로 취급한다.
- Closure Axiom: "이것들만 가능하다"를 명시해야 추론기가 제대로 분류한다.
"""

import tempfile
from pathlib import Path

from owlready2 import (
    Or,
    Thing,
    destroy_entity,
    get_ontology,
    sync_reasoner_pellet,
)
from rdflib import Graph

# 온톨로지 네임스페이스
PIZZA_NS = "http://www.pizza-ontology.com/pizza#"


class PizzaReasoningEngine:
    """피자 온톨로지 추론 엔진"""

    def __init__(self, ontology_path: str | Path | None = None):
        if ontology_path is None:
            ontology_path = Path(__file__).parent.parent.parent / "ontology" / "pizza.ttl"
        self.ontology_path = Path(ontology_path)
        self.onto = None
        self._load_ontology()

    def _load_ontology(self):
        """
        TTL 파일을 로드하여 owlready2 온톨로지 객체로 변환.

        학습 포인트:
        owlready2는 RDF/XML만 직접 로드 가능하므로,
        rdflib로 TTL → RDF/XML 변환 후 owlready2에 전달한다.
        """
        # 1단계: rdflib로 TTL 파싱
        g = Graph()
        g.parse(str(self.ontology_path), format="turtle")

        # 2단계: 임시 RDF/XML 파일로 변환
        with tempfile.NamedTemporaryFile(suffix=".owl", delete=False, mode="wb") as f:
            g.serialize(f, format="xml")
            owl_path = f.name

        # 3단계: owlready2로 로드
        self.onto = get_ontology(f"file://{owl_path}").load()

    def get_class(self, name: str):
        """온톨로지에서 클래스를 이름으로 조회"""
        cls = self.onto[name]
        if cls is None:
            raise ValueError(f"온톨로지에서 '{name}' 클래스를 찾을 수 없습니다.")
        return cls

    def get_all_topping_classes(self) -> list:
        """
        모든 토핑 클래스 목록 반환 (계층 구조 포함).
        PizzaTopping의 하위 클래스를 재귀적으로 탐색한다.
        """
        topping_cls = self.get_class("PizzaTopping")
        return list(topping_cls.descendants())

    def get_topping_hierarchy(self) -> dict:
        """토핑 클래스를 카테고리별 계층 구조로 반환"""
        topping_cls = self.get_class("PizzaTopping")
        hierarchy = {}

        for category in topping_cls.subclasses():
            cat_name = category.name
            children = []
            for child in category.descendants():
                if child != category:
                    children.append({
                        "name": child.name,
                        "label": self._get_label(child),
                        "spiciness": self._get_spiciness_for_class(child),
                        "allergens": self._get_allergens_for_class(child),
                    })
            hierarchy[cat_name] = {
                "label": self._get_label(category),
                "toppings": children,
            }

        return hierarchy

    def create_pizza(self, topping_names: list[str]) -> Thing:
        """
        사용자가 선택한 토핑으로 피자 인스턴스를 생성.

        학습 포인트:
        온톨로지에서 "인스턴스(Individual)"를 만드는 것은
        "이 세계에 이런 구체적인 피자가 존재한다"고 선언하는 것이다.
        """
        with self.onto:
            # 피자 인스턴스 생성
            pizza = self.get_class("Pizza")("custom_pizza")

            # 각 토핑 인스턴스 생성 및 연결
            for i, name in enumerate(topping_names):
                topping_cls = self.get_class(name)
                topping_instance = topping_cls(f"topping_{i}_{name}")
                pizza.hasTopping.append(topping_instance)

            # Closure Axiom 추가
            # 학습 포인트:
            # OWL은 기본적으로 Open World Assumption을 사용한다.
            # 즉, "토핑을 3개 올렸다"고 해서 "3개만 있다"고 추론하지 않는다.
            # "아직 모르는 토핑이 더 있을 수도 있다"고 본다.
            #
            # 그래서 "이 토핑들만 있다"를 명시하는 closure axiom이 필요하다.
            # 없으면 마르게리타(모짜렐라+토마토)도 채식으로 분류되지 않는다.
            # → "아직 모르는 고기 토핑이 있을 수도 있으니까"
            if topping_names:
                topping_classes = [self.get_class(name) for name in topping_names]
                pizza.is_a.append(
                    self.onto.hasTopping.only(Or(topping_classes))
                )

        return pizza

    def run_reasoner(self):
        """
        HermiT/Pellet 추론기 실행.

        학습 포인트:
        추론기가 하는 일:
        1. 모든 클래스의 equivalentClass 공리를 확인
        2. 각 인스턴스가 어떤 정의 클래스(Defined Class)에 해당하는지 판단
        3. 새로운 타입 정보를 인스턴스에 추가
        4. 프로퍼티 값도 추론 (Pellet의 경우)

        예) 모짜렐라+토마토 피자 인스턴스 →
            VegetarianPizza의 조건("토핑이 전부 비고기/비생선")을 만족 →
            자동으로 VegetarianPizza 타입이 추가됨
        """
        with self.onto:
            sync_reasoner_pellet(
                infer_property_values=True,
                infer_data_property_values=True,
            )

    def classify_pizza(self, topping_names: list[str]) -> dict:
        """토핑 목록으로 피자를 생성하고, 추론 결과 + 추론 트레이스를 반환."""
        trace: list[dict] = []

        # ── 1단계: 피자 인스턴스 생성 ──
        trace.append({
            "step": 1,
            "title": "피자 인스턴스 생성",
            "description": "온톨로지에 \"custom_pizza\"라는 개별체(Individual)를 선언합니다.",
            "detail": "custom_pizza  rdf:type  Pizza",
            "concept": "Individual (개별체)",
        })

        # ── 2단계: 토핑 인스턴스 생성 & 연결 ──
        topping_triples = []
        for i, name in enumerate(topping_names):
            cls = self.get_class(name)
            label = self._get_label(cls)
            # 토핑의 클래스 계층 추적
            ancestors = [
                a.name for a in cls.ancestors()
                if hasattr(a, "name") and a.name not in ("Thing", name, "PizzaTopping", "Food")
            ]
            ancestor_chain = " → ".join([name] + ancestors) if ancestors else name

            topping_triples.append(
                f"topping_{i}  rdf:type  {name}\n"
                f"  클래스 계층: {ancestor_chain}\n"
                f"  custom_pizza  hasTopping  topping_{i}"
            )

        trace.append({
            "step": 2,
            "title": "토핑 인스턴스 생성 및 연결",
            "description": f"{len(topping_names)}개의 토핑 개별체를 만들고 hasTopping 관계로 피자에 연결합니다.",
            "detail": "\n\n".join(topping_triples),
            "concept": "Object Property (hasTopping)",
        })

        # ── 3단계: Closure Axiom ──
        topping_labels = [self._get_label(self.get_class(n)) for n in topping_names]
        closure_str = " or ".join(topping_names)
        trace.append({
            "step": 3,
            "title": "Closure Axiom 추가",
            "description": (
                "\"이 토핑들만 존재한다\"를 명시합니다. "
                "이것이 없으면 Open World Assumption에 의해 "
                "\"아직 모르는 고기 토핑이 있을 수도 있다\"고 간주되어 "
                "채식 피자로 분류되지 않습니다."
            ),
            "detail": f"custom_pizza  hasTopping  only ({closure_str})",
            "concept": "Closure Axiom / Open World Assumption",
        })

        # 실제 인스턴스 생성
        pizza = self.create_pizza(topping_names)

        # ── 추론 전 is_a 상태 기록 ──
        before_types = [
            cls.name for cls in pizza.is_a
            if hasattr(cls, "name")
        ]
        trace.append({
            "step": 4,
            "title": "추론 전 pizza.is_a 상태",
            "description": "추론기 실행 전, 피자 인스턴스에 명시적으로 선언된 타입만 있습니다.",
            "detail": f"pizza.is_a = {before_types}",
            "concept": "Asserted Types (명시적 선언)",
        })

        try:
            # ── 4단계: 추론기 실행 ──
            self.run_reasoner()

            # ── 추론 후 is_a 상태 ──
            after_types_raw = pizza.is_a
            after_type_names = [
                cls.name for cls in after_types_raw
                if hasattr(cls, "name")
            ]
            inferred_types = [
                cls.name for cls in after_types_raw
                if hasattr(cls, "name") and cls.name not in ("Pizza", "Thing", "NamedPizza", "Food")
            ]
            newly_added = [t for t in after_type_names if t not in before_types]

            trace.append({
                "step": 5,
                "title": "추론기 실행 (Realization)",
                "description": (
                    "Pellet이 온톨로지의 모든 Defined Class(equivalentClass가 있는 클래스)의 "
                    "조건을 custom_pizza에 대조합니다. "
                    "조건에 맞으면 해당 타입을 pizza.is_a에 자동으로 추가합니다."
                ),
                "detail": f"pizza.is_a = {after_type_names}",
                "concept": "Realization (인스턴스 분류)",
            })

            # ── 5단계: 각 Defined Class별 매칭 상세 ──
            defined_classes = {
                "VegetarianPizza": {
                    "condition": "Pizza이면서, 모든 토핑이 (CheeseTopping ∪ VegetableTopping ∪ FruitTopping ∪ NutTopping ∪ HerbSpiceTopping ∪ SauceTopping)에 속하는 피자",
                    "check_fn": lambda: self._trace_vegetarian_check(topping_names),
                },
                "SpicyPizza": {
                    "condition": "Pizza이면서, hasSpiciness가 Hot인 토핑이 하나라도 있는 피자",
                    "check_fn": lambda: self._trace_spicy_check(topping_names),
                },
                "CheeseyPizza": {
                    "condition": "Pizza이면서, CheeseTopping 계열 토핑이 하나라도 있는 피자",
                    "check_fn": lambda: self._trace_cheese_check(topping_names),
                },
                "MeatyPizza": {
                    "condition": "Pizza이면서, MeatTopping 계열 토핑이 하나라도 있는 피자",
                    "check_fn": lambda: self._trace_meat_check(topping_names),
                },
            }

            match_details = []
            for cls_name, info in defined_classes.items():
                matched = cls_name in inferred_types
                check_detail = info["check_fn"]()
                symbol = "✅" if matched else "❌"
                match_details.append(
                    f"{symbol} {cls_name}\n"
                    f"  조건: {info['condition']}\n"
                    f"  검증: {check_detail}\n"
                    f"  결과: {'매칭됨 → is_a에 추가!' if matched else '매칭 안 됨'}"
                )

            trace.append({
                "step": 6,
                "title": "Defined Class 매칭 상세",
                "description": (
                    "추론기가 각 Defined Class(equivalentClass로 정의된 클래스)의 "
                    "필요충분조건을 custom_pizza에 대조한 결과입니다."
                ),
                "detail": "\n\n".join(match_details),
                "concept": "equivalentClass (필요충분조건)",
            })

            # ── 분류 결과 ──
            is_vegetarian = "VegetarianPizza" in inferred_types
            is_spicy = "SpicyPizza" in inferred_types
            is_cheesy = "CheeseyPizza" in inferred_types
            is_meaty = "MeatyPizza" in inferred_types

            allergens = self._collect_allergens(topping_names)

            toppings_info = []
            for name in topping_names:
                cls = self.get_class(name)
                toppings_info.append({
                    "name": name,
                    "label": self._get_label(cls),
                    "spiciness": self._get_spiciness_for_class(cls),
                })

            return {
                "isVegetarian": is_vegetarian,
                "isSpicy": is_spicy,
                "isCheesy": is_cheesy,
                "isMeaty": is_meaty,
                "allergens": allergens,
                "inferredTypes": inferred_types,
                "toppings": toppings_info,
                "trace": trace,
            }
        finally:
            self._cleanup()

    # ── 추론 트레이스 헬퍼 ──

    def _trace_vegetarian_check(self, topping_names: list[str]) -> str:
        """채식 피자 조건 매칭 과정을 문자열로 반환"""
        veggie_categories = {"CheeseTopping", "VegetableTopping", "FruitTopping",
                             "NutTopping", "HerbSpiceTopping", "SauceTopping", "PepperTopping"}
        lines = []
        all_ok = True
        for name in topping_names:
            cls = self.get_class(name)
            ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
            parent_cat = ancestors & veggie_categories
            if parent_cat:
                lines.append(f"  {name} → {', '.join(parent_cat)} (채식 카테고리) ✅")
            else:
                meat_fish = ancestors & {"MeatTopping", "FishTopping"}
                lines.append(f"  {name} → {', '.join(meat_fish or {'?'})} (비채식) ❌")
                all_ok = False
        return "\n".join(lines)

    def _trace_spicy_check(self, topping_names: list[str]) -> str:
        """매운맛 피자 조건 매칭 과정을 문자열로 반환"""
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            spiciness = self._get_spiciness_for_class(cls)
            symbol = "🔥" if spiciness == "Hot" else "  "
            lines.append(f"  {name} → hasSpiciness = {spiciness} {symbol}")
        return "\n".join(lines)

    def _trace_cheese_check(self, topping_names: list[str]) -> str:
        """치즈 피자 조건 매칭 과정을 문자열로 반환"""
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
            is_cheese = "CheeseTopping" in ancestors
            symbol = "✅" if is_cheese else "—"
            lines.append(f"  {name} → CheeseTopping의 하위? {symbol}")
        return "\n".join(lines)

    def _trace_meat_check(self, topping_names: list[str]) -> str:
        """고기 피자 조건 매칭 과정을 문자열로 반환"""
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
            is_meat = "MeatTopping" in ancestors
            symbol = "✅" if is_meat else "—"
            lines.append(f"  {name} → MeatTopping의 하위? {symbol}")
        return "\n".join(lines)

    def _collect_allergens(self, topping_names: list[str]) -> list[dict]:
        """
        토핑 클래스 계층을 순회하며 알러겐 수집.

        학습 포인트:
        CheeseTopping의 subClassOf 제약에 "hasAllergen some DairyAllergen"이 있다.
        MozzarellaTopping은 CheeseTopping의 하위 클래스이므로,
        이 제약을 상속받아 "유제품 알러겐 포함"이 자동으로 추론된다.
        """
        allergen_map = {
            "gluten": {"name": "GlutenAllergen", "label": "글루텐"},
            "dairy": {"name": "DairyAllergen", "label": "유제품"},
            "nut": {"name": "NutAllergen", "label": "견과류"},
            "shellfish": {"name": "ShellfishAllergen", "label": "갑각류"},
            "fish": {"name": "FishAllergen", "label": "생선"},
            "nightshade": {"name": "NightshadeAllergen", "label": "가지과"},
        }

        found_allergens = []
        # 피자 자체에 글루텐 포함
        found_allergens.append({
            "name": "GlutenAllergen",
            "label": "글루텐",
            "source": "피자 도우",
        })

        seen = {"GlutenAllergen"}

        for topping_name in topping_names:
            cls = self.get_class(topping_name)
            # 클래스와 모든 조상 클래스의 제약 조건 순회
            for ancestor in cls.ancestors():
                for restriction in getattr(ancestor, "is_a", []):
                    allergen_id = self._extract_allergen_from_restriction(restriction)
                    if allergen_id and allergen_id in allergen_map:
                        info = allergen_map[allergen_id]
                        if info["name"] not in seen:
                            seen.add(info["name"])
                            found_allergens.append({
                                "name": info["name"],
                                "label": info["label"],
                                "source": self._get_label(cls),
                            })

        return found_allergens

    def _extract_allergen_from_restriction(self, restriction) -> str | None:
        """OWL 제약 조건에서 알러겐 ID 추출"""
        try:
            if (
                hasattr(restriction, "property")
                and hasattr(restriction.property, "name")
                and restriction.property.name == "hasAllergen"
                and hasattr(restriction, "value")
                and restriction.value is not None
            ):
                return restriction.value.name
        except Exception:
            pass
        return None

    def _get_spiciness_for_class(self, cls) -> str:
        """클래스의 매운맛 수준 추출"""
        for ancestor in cls.ancestors():
            for restriction in getattr(ancestor, "is_a", []):
                try:
                    if (
                        hasattr(restriction, "property")
                        and hasattr(restriction.property, "name")
                        and restriction.property.name == "hasSpiciness"
                        and hasattr(restriction, "value")
                        and restriction.value is not None
                    ):
                        return restriction.value.name
                except Exception:
                    continue
        return "Unknown"

    def _get_label(self, entity) -> str:
        """엔티티의 rdfs:label 반환 (없으면 이름 반환)"""
        labels = getattr(entity, "label", [])
        if labels:
            return str(labels[0])
        return entity.name if hasattr(entity, "name") else str(entity)

    def _get_allergens_for_class(self, cls) -> list[str]:
        """특정 클래스의 알러겐 목록 반환"""
        allergens = []
        for ancestor in cls.ancestors():
            for restriction in getattr(ancestor, "is_a", []):
                allergen_id = self._extract_allergen_from_restriction(restriction)
                if allergen_id:
                    allergens.append(allergen_id)
        return allergens

    def _cleanup(self):
        """임시 인스턴스 제거"""
        for individual in list(self.onto.individuals()):
            # 알러겐 인스턴스(gluten, dairy 등)는 유지
            if individual.name.startswith(("custom_pizza", "topping_")):
                destroy_entity(individual)

    def get_named_pizzas(self) -> list[dict]:
        """이름 있는 피자 목록 반환"""
        named_pizza_cls = self.get_class("NamedPizza")
        pizzas = []
        for pizza_cls in named_pizza_cls.subclasses():
            pizzas.append({
                "name": pizza_cls.name,
                "label": self._get_label(pizza_cls),
            })
        return pizzas
