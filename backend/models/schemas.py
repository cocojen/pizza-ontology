"""API 요청/응답 Pydantic 모델"""

from pydantic import BaseModel


# --- 요청 스키마 ---

class ClassifyRequest(BaseModel):
    """피자 분류 요청"""
    toppings: list[str]


class ContradictionRequest(BaseModel):
    """모순 감지 요청"""
    toppings: list[str]
    exclude_spicy: bool = False
    exclude_meat: bool = False
    vegetarian: bool = False
    allergen_exclusions: list[str] = []


# --- 응답 스키마 ---

class AllergenInfo(BaseModel):
    name: str
    label: str
    source: str


class ToppingInfo(BaseModel):
    name: str
    label: str
    spiciness: str
    allergens: list[str] = []


class ToppingCategory(BaseModel):
    label: str
    toppings: list[ToppingInfo]


class TraceStep(BaseModel):
    step: int
    title: str
    description: str
    detail: str
    concept: str


class RdfTriple(BaseModel):
    subject: str
    predicate: str
    object: str


class ClassifyResponse(BaseModel):
    isVegetarian: bool
    isSpicy: bool
    isCheesy: bool
    isMeaty: bool
    allergens: list[AllergenInfo]
    inferredTypes: list[str]
    toppings: list[dict]
    trace: list[TraceStep] = []
    assertedTriples: list[RdfTriple] = []
    inferredTriples: list[RdfTriple] = []


class ContradictionInfo(BaseModel):
    type: str
    message: str
    messageKo: str
    topping: str
    detail: str = ""


class ContradictionResponse(BaseModel):
    contradictions: list[ContradictionInfo]
    hasContradictions: bool


class NamedPizzaInfo(BaseModel):
    name: str
    label: str
