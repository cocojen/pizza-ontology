"""
백엔드 다국어 텍스트 정의

추론 트레이스, 알러겐 라벨 등 사용자에게 표시되는
백엔드 생성 텍스트의 영어/한국어 버전을 관리한다.
"""

# 알러겐 라벨 (언어별)
ALLERGEN_LABELS_I18N: dict[str, dict[str, str]] = {
    "en": {
        "gluten": "Gluten",
        "dairy": "Dairy",
        "nut": "Nuts",
        "fish": "Fish",
        "shellfish": "Shellfish",
        "nightshade": "Nightshade",
    },
    "ko": {
        "gluten": "글루텐",
        "dairy": "유제품",
        "nut": "견과류",
        "fish": "생선",
        "shellfish": "갑각류",
        "nightshade": "가지과",
    },
}

# 알러겐 기본 소스 라벨
DOUGH_SOURCE: dict[str, str] = {
    "en": "Pizza dough",
    "ko": "피자 도우",
}

# 추론 트레이스 텍스트
TRACE_TEXTS: dict[str, dict] = {
    "en": {
        "step1_title": "Create Pizza Instance",
        "step1_desc": 'Declares an Individual named "custom_pizza" in the ontology.',
        "step1_concept": "Individual",

        "step2_title": "Create & Link Topping Instances",
        "step2_desc": "{n} topping individuals are created and linked to the pizza via hasTopping.",
        "step2_concept": "Object Property (hasTopping)",
        "class_hierarchy": "Class hierarchy",

        "step3_title": "Add Closure Axiom",
        "step3_desc": (
            'States "only these toppings exist." '
            "Without this, the Open World Assumption would consider "
            '"there might be unknown meat toppings," '
            "preventing vegetarian classification."
        ),
        "step3_concept": "Closure Axiom / Open World Assumption",

        "step4_title": "Pre-reasoning pizza.is_a State",
        "step4_desc": "Before running the reasoner, only explicitly declared types exist on the pizza instance.",
        "step4_concept": "Asserted Types",

        "step5_title": "Run Reasoner (Realization)",
        "step5_desc": (
            "Pellet checks every Defined Class (classes with equivalentClass) "
            "against custom_pizza. "
            "If conditions are met, the type is automatically added to pizza.is_a."
        ),
        "step5_concept": "Realization",

        "step6_title": "Defined Class Matching Details",
        "step6_desc": (
            "Results of the reasoner checking each Defined Class's "
            "necessary and sufficient conditions against custom_pizza."
        ),
        "step6_concept": "equivalentClass",
    },
    "ko": {
        "step1_title": "피자 인스턴스 생성",
        "step1_desc": '온톨로지에 "custom_pizza"라는 개별체(Individual)를 선언합니다.',
        "step1_concept": "Individual (개별체)",

        "step2_title": "토핑 인스턴스 생성 및 연결",
        "step2_desc": "{n}개의 토핑 개별체를 만들고 hasTopping 관계로 피자에 연결합니다.",
        "step2_concept": "Object Property (hasTopping)",
        "class_hierarchy": "클래스 계층",

        "step3_title": "Closure Axiom 추가",
        "step3_desc": (
            '"이 토핑들만 존재한다"를 명시합니다. '
            "이것이 없으면 Open World Assumption에 의해 "
            '"아직 모르는 고기 토핑이 있을 수도 있다"고 간주되어 '
            "채식 피자로 분류되지 않습니다."
        ),
        "step3_concept": "Closure Axiom / Open World Assumption",

        "step4_title": "추론 전 pizza.is_a 상태",
        "step4_desc": "추론기 실행 전, 피자 인스턴스에 명시적으로 선언된 타입만 있습니다.",
        "step4_concept": "Asserted Types (명시적 선언)",

        "step5_title": "추론기 실행 (Realization)",
        "step5_desc": (
            "Pellet이 온톨로지의 모든 Defined Class(equivalentClass가 있는 클래스)의 "
            "조건을 custom_pizza에 대조합니다. "
            "조건에 맞으면 해당 타입을 pizza.is_a에 자동으로 추가합니다."
        ),
        "step5_concept": "Realization (인스턴스 분류)",

        "step6_title": "Defined Class 매칭 상세",
        "step6_desc": (
            "추론기가 각 Defined Class(equivalentClass로 정의된 클래스)의 "
            "필요충분조건을 custom_pizza에 대조한 결과입니다."
        ),
        "step6_concept": "equivalentClass (필요충분조건)",
    },
}

# Defined Class 조건 설명
DEFINED_CLASS_CONDITIONS: dict[str, dict[str, str]] = {
    "en": {
        "VegetarianPizza": (
            "A Pizza where all toppings belong to "
            "(CheeseTopping ∪ VegetableTopping ∪ FruitTopping "
            "∪ NutTopping ∪ HerbSpiceTopping ∪ SauceTopping)"
        ),
        "SpicyPizza": "A Pizza with at least one topping that hasSpiciness = Hot",
        "CheeseyPizza": "A Pizza with at least one CheeseTopping",
        "MeatyPizza": "A Pizza with at least one MeatTopping",
    },
    "ko": {
        "VegetarianPizza": (
            "Pizza이면서, 모든 토핑이 (CheeseTopping ∪ VegetableTopping "
            "∪ FruitTopping ∪ NutTopping ∪ HerbSpiceTopping ∪ SauceTopping)에 속하는 피자"
        ),
        "SpicyPizza": "Pizza이면서, hasSpiciness가 Hot인 토핑이 하나라도 있는 피자",
        "CheeseyPizza": "Pizza이면서, CheeseTopping 계열 토핑이 하나라도 있는 피자",
        "MeatyPizza": "Pizza이면서, MeatTopping 계열 토핑이 하나라도 있는 피자",
    },
}

# 추론 트레이스 헬퍼 텍스트
TRACE_HELPER_TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "vegetarian_category": "vegetarian category",
        "non_vegetarian": "non-vegetarian",
        "sub_of_cheese": "subclass of CheeseTopping?",
        "sub_of_meat": "subclass of MeatTopping?",
        "condition": "Condition",
        "check": "Check",
        "result": "Result",
        "matched": "Matched → added to is_a!",
        "not_matched": "Not matched",
    },
    "ko": {
        "vegetarian_category": "채식 카테고리",
        "non_vegetarian": "비채식",
        "sub_of_cheese": "CheeseTopping의 하위?",
        "sub_of_meat": "MeatTopping의 하위?",
        "condition": "조건",
        "check": "검증",
        "result": "결과",
        "matched": "매칭됨 → is_a에 추가!",
        "not_matched": "매칭 안 됨",
    },
}


def get_trace_texts(lang: str = "en") -> dict:
    """트레이스 텍스트 반환"""
    return TRACE_TEXTS.get(lang, TRACE_TEXTS["en"])


def get_allergen_label(allergen_id: str, lang: str = "en") -> str:
    """알러겐 라벨 반환"""
    labels = ALLERGEN_LABELS_I18N.get(lang, ALLERGEN_LABELS_I18N["en"])
    return labels.get(allergen_id, allergen_id)


def get_dough_source(lang: str = "en") -> str:
    """피자 도우 소스 라벨 반환"""
    return DOUGH_SOURCE.get(lang, DOUGH_SOURCE["en"])


def get_defined_class_condition(cls_name: str, lang: str = "en") -> str:
    """Defined Class 조건 설명 반환"""
    conditions = DEFINED_CLASS_CONDITIONS.get(lang, DEFINED_CLASS_CONDITIONS["en"])
    return conditions.get(cls_name, cls_name)


def get_helper_text(key: str, lang: str = "en") -> str:
    """추론 트레이스 헬퍼 텍스트 반환"""
    texts = TRACE_HELPER_TEXTS.get(lang, TRACE_HELPER_TEXTS["en"])
    return texts.get(key, key)
