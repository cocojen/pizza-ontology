"""추론 API 라우터"""

from fastapi import APIRouter, HTTPException

from backend.models.schemas import (
    ClassifyRequest,
    ClassifyResponse,
    ContradictionInfo,
    ContradictionRequest,
    ContradictionResponse,
)
from backend.reasoning.contradiction_detector import (
    ContradictionDetector,
    UserPreference,
)
from backend.reasoning.engine import PizzaReasoningEngine

router = APIRouter(prefix="/api/reasoning", tags=["reasoning"])

# 엔진은 앱 시작 시 한 번만 초기화 (온톨로지 로딩 비용 절감)
_engine: PizzaReasoningEngine | None = None


def get_engine() -> PizzaReasoningEngine:
    global _engine
    if _engine is None:
        _engine = PizzaReasoningEngine()
    return _engine


@router.post("/classify", response_model=ClassifyResponse)
def classify_pizza(request: ClassifyRequest):
    """
    피자 분류 추론 API.

    토핑 목록을 받아서 OWL 추론기를 실행하고,
    채식/매운맛/알러겐 등의 분류 결과를 반환한다.
    """
    engine = get_engine()

    try:
        result = engine.classify_pizza(request.toppings)
        return ClassifyResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reasoning failed: {str(e)}",
        )


@router.post("/contradictions", response_model=ContradictionResponse)
def detect_contradictions(request: ContradictionRequest):
    """
    모순 감지 API.

    사용자의 토핑 선택과 선호도(매운맛 제외, 채식 등)를 비교하여
    모순이 있는지 감지한다.

    예시 요청:
    {
        "toppings": ["JalapenoPepperTopping"],
        "exclude_spicy": true
    }
    → 할라피뇨는 Hot 매운맛이므로, "매운 거 빼주세요" 요청과 모순됨
    """
    engine = get_engine()
    detector = ContradictionDetector(engine)

    preference = UserPreference(
        selected_toppings=request.toppings,
        exclude_spicy=request.exclude_spicy,
        exclude_meat=request.exclude_meat,
        vegetarian=request.vegetarian,
        allergen_exclusions=request.allergen_exclusions,
    )

    contradictions = detector.detect(preference)

    return ContradictionResponse(
        contradictions=[
            ContradictionInfo(
                type=c.type.value,
                message=c.message,
                messageKo=c.message_ko,
                topping=c.topping,
                detail=c.detail,
            )
            for c in contradictions
        ],
        hasContradictions=len(contradictions) > 0,
    )
