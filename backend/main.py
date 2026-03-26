"""
피자 온톨로지 추론 서버

FastAPI 기반 백엔드. OWL 온톨로지 추론 결과를
REST API로 제공한다.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import ALLOWED_ORIGINS
from backend.reasoning.engine import PizzaReasoningEngine
from backend.routers import pizza, reasoning, topping


@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작 시 추론 엔진 초기화, 종료 시 정리"""
    app.state.engine = PizzaReasoningEngine()
    yield


app = FastAPI(
    title="Pizza Ontology Reasoning API",
    description="OWL 온톨로지 기반 피자 추론 서버 (채식 분류, 알러겐 추론, 모순 감지)",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

# 라우터 등록
app.include_router(reasoning.router)
app.include_router(topping.router)
app.include_router(pizza.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pizza-ontology-reasoner"}
