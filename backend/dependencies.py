"""FastAPI 의존성 주입"""

from fastapi import Request

from backend.reasoning.engine import PizzaReasoningEngine


def get_engine(request: Request) -> PizzaReasoningEngine:
    """앱 lifespan에서 초기화된 추론 엔진 반환"""
    return request.app.state.engine
