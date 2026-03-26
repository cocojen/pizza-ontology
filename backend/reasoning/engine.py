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

import os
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

from backend.config import ONTOLOGY_PATH
from backend.reasoning.constants import (
    ALLERGEN_MAP,
    EXCLUDED_INFERRED_TYPES,
    MEAT_CATEGORIES,
    NAMED_PIZZA_CLASS,
    PIZZA_CLASS,
    TOPPING_CLASS,
    VEGETARIAN_TOPPING_CATEGORIES,
)
from backend.reasoning.i18n import (
    get_allergen_label,
    get_defined_class_condition,
    get_dough_source,
    get_helper_text,
    get_trace_texts,
)


class PizzaReasoningEngine:
    """피자 온톨로지 추론 엔진"""

    def __init__(self, ontology_path: str | Path | None = None):
        if ontology_path is None:
            ontology_path = ONTOLOGY_PATH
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
        if not self.ontology_path.exists():
            raise FileNotFoundError(
                f"온톨로지 파일을 찾을 수 없습니다: {self.ontology_path}"
            )

        # 1단계: rdflib로 TTL 파싱
        g = Graph()
        g.parse(str(self.ontology_path), format="turtle")

        # 2단계: 임시 RDF/XML 파일로 변환
        owl_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".owl", delete=False, mode="wb") as f:
                g.serialize(f, format="xml")
                owl_path = f.name

            # 3단계: owlready2로 로드
            self.onto = get_ontology(f"file://{owl_path}").load()
        finally:
            # 임시 파일 정리
            if owl_path and os.path.exists(owl_path):
                os.remove(owl_path)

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
        topping_cls = self.get_class(TOPPING_CLASS)
        return list(topping_cls.descendants())

    def get_topping_hierarchy(self, lang: str = "en") -> dict:
        """토핑 클래스를 카테고리별 계층 구조로 반환"""
        topping_cls = self.get_class(TOPPING_CLASS)
        hierarchy = {}

        for category in topping_cls.subclasses():
            cat_name = category.name
            children = []
            for child in category.descendants():
                if child != category:
                    children.append({
                        "name": child.name,
                        "label": self._get_label(child, lang),
                        "spiciness": self._get_spiciness_for_class(child),
                        "allergens": self._get_allergens_for_class(child),
                    })
            hierarchy[cat_name] = {
                "label": self._get_label(category, lang),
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
            pizza = self.get_class(PIZZA_CLASS)("custom_pizza")

            # 각 토핑 인스턴스 생성 및 연결
            for i, name in enumerate(topping_names):
                topping_cls = self.get_class(name)
                topping_instance = topping_cls(f"topping_{i}_{name}")
                pizza.hasTopping.append(topping_instance)

            # Closure Axiom 추가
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
        """
        with self.onto:
            sync_reasoner_pellet(
                infer_property_values=True,
                infer_data_property_values=True,
            )

    def classify_pizza(self, topping_names: list[str], lang: str = "en") -> dict:
        """토핑 목록으로 피자를 생성하고, 추론 결과 + 추론 트레이스를 반환."""
        tt = get_trace_texts(lang)
        trace: list[dict] = []

        # ── 1단계: 피자 인스턴스 생성 ──
        trace.append({
            "step": 1,
            "title": tt["step1_title"],
            "description": tt["step1_desc"],
            "detail": f"custom_pizza  rdf:type  {PIZZA_CLASS}",
            "concept": tt["step1_concept"],
        })

        # ── 2단계: 토핑 인스턴스 생성 & 연결 ──
        hierarchy_label = tt["class_hierarchy"]
        topping_triples = []
        for i, name in enumerate(topping_names):
            cls = self.get_class(name)
            ancestors = [
                a.name for a in cls.ancestors()
                if hasattr(a, "name") and a.name not in ("Thing", name, TOPPING_CLASS, "Food")
            ]
            ancestor_chain = " → ".join([name] + ancestors) if ancestors else name

            topping_triples.append(
                f"topping_{i}  rdf:type  {name}\n"
                f"  {hierarchy_label}: {ancestor_chain}\n"
                f"  custom_pizza  hasTopping  topping_{i}"
            )

        trace.append({
            "step": 2,
            "title": tt["step2_title"],
            "description": tt["step2_desc"].format(n=len(topping_names)),
            "detail": "\n\n".join(topping_triples),
            "concept": tt["step2_concept"],
        })

        # ── 3단계: Closure Axiom ──
        closure_str = " or ".join(topping_names)
        trace.append({
            "step": 3,
            "title": tt["step3_title"],
            "description": tt["step3_desc"],
            "detail": f"custom_pizza  hasTopping  only ({closure_str})",
            "concept": tt["step3_concept"],
        })

        # 실제 인스턴스 생성
        pizza = self.create_pizza(topping_names)

        # ── 추론 전 asserted 트리플 수집 ──
        asserted_triples = []
        asserted_triples.append({
            "subject": "custom_pizza",
            "predicate": "rdf:type",
            "object": PIZZA_CLASS,
        })
        for i, name in enumerate(topping_names):
            t_id = f"topping_{i}_{name}"
            asserted_triples.append({
                "subject": "custom_pizza",
                "predicate": "hasTopping",
                "object": t_id,
            })
            asserted_triples.append({
                "subject": t_id,
                "predicate": "rdf:type",
                "object": name,
            })
        if topping_names:
            closure_str = " or ".join(topping_names)
            asserted_triples.append({
                "subject": "custom_pizza",
                "predicate": "hasTopping only",
                "object": f"({closure_str})",
            })

        # ── 추론 전 is_a 상태 기록 ──
        before_types = [
            cls.name for cls in pizza.is_a
            if hasattr(cls, "name")
        ]
        trace.append({
            "step": 4,
            "title": tt["step4_title"],
            "description": tt["step4_desc"],
            "detail": f"pizza.is_a = {before_types}",
            "concept": tt["step4_concept"],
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
                if hasattr(cls, "name") and cls.name not in EXCLUDED_INFERRED_TYPES
            ]
            newly_added = [t for t in after_type_names if t not in before_types]

            trace.append({
                "step": 5,
                "title": tt["step5_title"],
                "description": tt["step5_desc"],
                "detail": f"pizza.is_a = {after_type_names}",
                "concept": tt["step5_concept"],
            })

            # ── 5단계: 각 Defined Class별 매칭 상세 ──
            ht = lambda key: get_helper_text(key, lang)
            defined_classes = {
                "VegetarianPizza": {
                    "condition": get_defined_class_condition("VegetarianPizza", lang),
                    "check_fn": lambda: self._trace_vegetarian_check(topping_names, lang),
                },
                "SpicyPizza": {
                    "condition": get_defined_class_condition("SpicyPizza", lang),
                    "check_fn": lambda: self._trace_spicy_check(topping_names),
                },
                "CheeseyPizza": {
                    "condition": get_defined_class_condition("CheeseyPizza", lang),
                    "check_fn": lambda: self._trace_cheese_check(topping_names, lang),
                },
                "MeatyPizza": {
                    "condition": get_defined_class_condition("MeatyPizza", lang),
                    "check_fn": lambda: self._trace_meat_check(topping_names, lang),
                },
            }

            match_details = []
            for cls_name, info in defined_classes.items():
                matched = cls_name in inferred_types
                check_detail = info["check_fn"]()
                symbol = "\u2705" if matched else "\u274c"
                match_details.append(
                    f"{symbol} {cls_name}\n"
                    f"  {ht('condition')}: {info['condition']}\n"
                    f"  {ht('check')}: {check_detail}\n"
                    f"  {ht('result')}: {ht('matched') if matched else ht('not_matched')}"
                )

            trace.append({
                "step": 6,
                "title": tt["step6_title"],
                "description": tt["step6_desc"],
                "detail": "\n\n".join(match_details),
                "concept": tt["step6_concept"],
            })

            # ── 분류 결과 ──
            is_vegetarian = "VegetarianPizza" in inferred_types
            is_spicy = "SpicyPizza" in inferred_types
            is_cheesy = "CheeseyPizza" in inferred_types
            is_meaty = "MeatyPizza" in inferred_types

            allergens = self._collect_allergens(topping_names, lang)

            toppings_info = []
            for name in topping_names:
                cls = self.get_class(name)
                toppings_info.append({
                    "name": name,
                    "label": self._get_label(cls, lang),
                    "spiciness": self._get_spiciness_for_class(cls),
                })

            # ── 추론 후 inferred 트리플 수집 ──
            inferred_triples = list(asserted_triples)
            for t_name in newly_added:
                inferred_triples.append({
                    "subject": "custom_pizza",
                    "predicate": "rdf:type",
                    "object": t_name,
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
                "assertedTriples": asserted_triples,
                "inferredTriples": inferred_triples,
            }
        finally:
            self._cleanup()

    # ── 추론 트레이스 헬퍼 ──

    def _trace_vegetarian_check(self, topping_names: list[str], lang: str = "en") -> str:
        """채식 피자 조건 매칭 과정을 문자열로 반환"""
        veg_label = get_helper_text("vegetarian_category", lang)
        non_veg_label = get_helper_text("non_vegetarian", lang)
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
            parent_cat = ancestors & VEGETARIAN_TOPPING_CATEGORIES
            if parent_cat:
                lines.append(f"  {name} → {', '.join(parent_cat)} ({veg_label}) \u2705")
            else:
                meat_fish = ancestors & (MEAT_CATEGORIES | {"FishTopping"})
                lines.append(f"  {name} → {', '.join(meat_fish or {'?'})} ({non_veg_label}) \u274c")
        return "\n".join(lines)

    def _trace_spicy_check(self, topping_names: list[str]) -> str:
        """매운맛 피자 조건 매칭 과정을 문자열로 반환"""
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            spiciness = self._get_spiciness_for_class(cls)
            symbol = "\U0001f525" if spiciness == "Hot" else "  "
            lines.append(f"  {name} → hasSpiciness = {spiciness} {symbol}")
        return "\n".join(lines)

    def _trace_cheese_check(self, topping_names: list[str], lang: str = "en") -> str:
        """치즈 피자 조건 매칭 과정을 문자열로 반환"""
        sub_label = get_helper_text("sub_of_cheese", lang)
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
            is_cheese = "CheeseTopping" in ancestors
            symbol = "\u2705" if is_cheese else "\u2014"
            lines.append(f"  {name} → {sub_label} {symbol}")
        return "\n".join(lines)

    def _trace_meat_check(self, topping_names: list[str], lang: str = "en") -> str:
        """고기 피자 조건 매칭 과정을 문자열로 반환"""
        sub_label = get_helper_text("sub_of_meat", lang)
        lines = []
        for name in topping_names:
            cls = self.get_class(name)
            ancestors = {a.name for a in cls.ancestors() if hasattr(a, "name")}
            is_meat = bool(ancestors & MEAT_CATEGORIES)
            symbol = "\u2705" if is_meat else "\u2014"
            lines.append(f"  {name} → {sub_label} {symbol}")
        return "\n".join(lines)

    def _collect_allergens(self, topping_names: list[str], lang: str = "en") -> list[dict]:
        """
        토핑 클래스 계층을 순회하며 알러겐 수집.

        학습 포인트:
        CheeseTopping의 subClassOf 제약에 "hasAllergen some DairyAllergen"이 있다.
        MozzarellaTopping은 CheeseTopping의 하위 클래스이므로,
        이 제약을 상속받아 "유제품 알러겐 포함"이 자동으로 추론된다.
        """
        gluten_info = ALLERGEN_MAP["gluten"]
        found_allergens = [
            {
                "name": gluten_info["name"],
                "label": get_allergen_label("gluten", lang),
                "source": get_dough_source(lang),
            }
        ]

        seen = {gluten_info["name"]}

        for topping_name in topping_names:
            cls = self.get_class(topping_name)
            for ancestor in cls.ancestors():
                for restriction in getattr(ancestor, "is_a", []):
                    allergen_id = self._extract_allergen_from_restriction(restriction)
                    if allergen_id and allergen_id in ALLERGEN_MAP:
                        info = ALLERGEN_MAP[allergen_id]
                        if info["name"] not in seen:
                            seen.add(info["name"])
                            found_allergens.append({
                                "name": info["name"],
                                "label": get_allergen_label(allergen_id, lang),
                                "source": self._get_label(cls, lang),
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

    def _get_label(self, entity, lang: str = "ko") -> str:
        """엔티티의 라벨 반환. lang=ko면 rdfs:label, lang=en이면 클래스명에서 생성."""
        if lang == "ko":
            labels = getattr(entity, "label", [])
            if labels:
                return str(labels[0])
        # 영어: 클래스명에서 Topping/Base 접미사 제거하고 CamelCase를 공백으로 분리
        name = entity.name if hasattr(entity, "name") else str(entity)
        return self._humanize_class_name(name)

    @staticmethod
    def _humanize_class_name(name: str) -> str:
        """CamelCase 클래스명을 사람이 읽기 쉬운 형태로 변환.
        예: MozzarellaTopping → Mozzarella, DeepPanBase → Deep Pan"""
        import re
        # 접미사 제거
        for suffix in ("Topping", "Base", "Pizza"):
            if name.endswith(suffix) and name != suffix:
                name = name[: -len(suffix)]
        # CamelCase → 공백 분리
        name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)
        name = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", name)
        return name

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
            if individual.name.startswith(("custom_pizza", "topping_")):
                destroy_entity(individual)

    def get_named_pizzas(self, lang: str = "en") -> list[dict]:
        """이름 있는 피자 목록 반환"""
        named_pizza_cls = self.get_class(NAMED_PIZZA_CLASS)
        pizzas = []
        for pizza_cls in named_pizza_cls.subclasses():
            pizzas.append({
                "name": pizza_cls.name,
                "label": self._get_label(pizza_cls, lang),
            })
        return pizzas
