"""
프로젝트 전역 설정

환경 변수로 오버라이드 가능한 설정값을 한 곳에서 관리한다.
"""

import os
from pathlib import Path

# 프로젝트 루트 경로
PROJECT_ROOT = Path(__file__).parent.parent

# 온톨로지 파일 경로
ONTOLOGY_PATH = Path(
    os.getenv("ONTOLOGY_PATH", PROJECT_ROOT / "ontology" / "pizza.ttl")
)

# CORS 허용 오리진 (쉼표 구분)
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:5173"
).split(",")
