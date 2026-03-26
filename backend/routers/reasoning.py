"""추론 API 라우터"""

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.dependencies import get_engine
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


@router.post("/classify", response_model=ClassifyResponse)
def classify_pizza(
    request: ClassifyRequest,
    lang: str = Query("en", pattern="^(en|ko)$"),
    engine: PizzaReasoningEngine = Depends(get_engine),
):
    """
    피자 분류 추론 API.

    토핑 목록을 받아서 OWL 추론기를 실행하고,
    채식/매운맛/알러겐 등의 분류 결과를 반환한다.
    """
    try:
        result = engine.classify_pizza(request.toppings, lang=lang)
        return ClassifyResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reasoning failed: {str(e)}",
        )


@router.post("/contradictions", response_model=ContradictionResponse)
def detect_contradictions(
    request: ContradictionRequest,
    lang: str = Query("en", pattern="^(en|ko)$"),
    engine: PizzaReasoningEngine = Depends(get_engine),
):
    """
    모순 감지 API.

    사용자의 토핑 선택과 선호도(매운맛 제외, 채식 등)를 비교하여
    모순이 있는지 감지한다.
    """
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
