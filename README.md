# Pizza Ontology Reasoner

맨체스터 대학의 Pizza Ontology를 참고한 **OWL 온톨로지 추론 학습 프로젝트**.

토핑을 선택하면 OWL 추론기(Pellet)가 자동으로:
- **채식 피자** 여부를 분류
- **알러지 위험**을 추론
- 주문 요청의 **모순을 감지** ("매운 거 빼주세요" + 할라피뇨 추가)

## 빠른 시작

```bash
# 의존성 설치
uv sync
cd frontend && npm install && cd ..

# 백엔드 실행 (터미널 1)
uv run uvicorn backend.main:app --reload

# 프론트엔드 실행 (터미널 2)
cd frontend && npm run dev
```

- 백엔드: http://localhost:8000
- 프론트엔드: http://localhost:5173
- API 문서: http://localhost:8000/docs

## 테스트

```bash
uv run pytest backend/tests/ -v
```

## 기술 스택

| 레이어 | 기술 |
|--------|------|
| 온톨로지 | OWL 2, RDF, RDFS, Turtle (.ttl) |
| 추론기 | owlready2 + Pellet (Java) |
| RDF 파싱 | rdflib (TTL → RDF/XML 변환) |
| 백엔드 | FastAPI + Pydantic |
| 프론트엔드 | React + TypeScript + Vite |

> **참고**: Java Runtime(JRE)이 필요합니다 (Pellet 추론기 실행용).

## 핵심 학습 포인트

1. **클래스 계층과 상속** — `MozzarellaTopping → CheeseTopping → PizzaTopping`
2. **Object Property** — `hasTopping`, `hasAllergen`, `hasSpiciness`
3. **제약조건 (Restrictions)** — `some`, `only`, `value`
4. **Defined vs Primitive Class** — `VegetarianPizza`(equivalentClass) vs `Pizza`(subClassOf만)
5. **Disjoint Classes** — 고기 토핑이면서 동시에 채소 토핑일 수 없음
6. **Open World Assumption** — 명시하지 않은 것은 "모른다"
7. **Closure Axiom** — "이 토핑들만 있다"를 명시해야 채식 추론이 동작

## 프로젝트 구조

```
pizza-ontology/
├── ontology/pizza.ttl          # 메인 온톨로지 (클래스, 프로퍼티, 공리)
├── backend/
│   ├── main.py                 # FastAPI 서버
│   ├── reasoning/
│   │   ├── engine.py           # 추론 엔진 코어 (owlready2)
│   │   └── contradiction_detector.py  # 모순 감지기
│   ├── models/schemas.py       # Pydantic 스키마
│   ├── routers/                # API 엔드포인트
│   └── tests/                  # pytest 테스트
└── frontend/                   # React UI
```
