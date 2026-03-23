"""
피자 온톨로지 추론 서버

FastAPI 기반 백엔드. OWL 온톨로지 추론 결과를
REST API로 제공한다.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import pizza, reasoning, topping

app = FastAPI(
    title="Pizza Ontology Reasoning API",
    description="OWL 온톨로지 기반 피자 추론 서버 (채식 분류, 알러겐 추론, 모순 감지)",
    version="0.1.0",
)

# CORS 설정 (React 개발 서버 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(reasoning.router)
app.include_router(topping.router)
app.include_router(pizza.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pizza-ontology-reasoner"}
