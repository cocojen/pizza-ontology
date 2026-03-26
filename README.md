# Pizza Ontology Reasoner

An OWL ontology reasoning learning project based on the University of Manchester's Pizza Ontology.

Select toppings and the OWL reasoner (Pellet) will automatically:
- **Classify** your pizza as vegetarian, spicy, cheesy, or meaty
- **Infer allergen risks** from the topping class hierarchy
- **Detect contradictions** in your order (e.g., "no spicy toppings" + jalapeño)

The RDF graph view visualizes the reasoning process — **green nodes/edges represent relationships inferred by the OWL ontology**, distinguishing them from the asserted (explicitly declared) facts.

## Quick Start (Docker)

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Quick Start (Local Development)

**Requirements**: Python 3.11+, Node.js 20+, Java Runtime (JRE)

```bash
# Install dependencies
uv sync
cd frontend && npm install && cd ..

# Run backend (terminal 1)
uv run uvicorn backend.main:app --reload

# Run frontend (terminal 2)
cd frontend && npm run dev
```

- Backend: http://localhost:8000
- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs

## Language Support

The app supports both **English** (default) and **Korean**. Click the language toggle button in the header to switch. The setting is persisted in localStorage.

## Tests

```bash
uv run pytest backend/tests/ -v
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Ontology | OWL 2, RDF, RDFS, Turtle (.ttl) |
| Reasoner | owlready2 + Pellet (Java) |
| RDF Parsing | rdflib (TTL → RDF/XML) |
| Backend | FastAPI + Pydantic |
| Frontend | React + TypeScript + Vite |
| Graph Visualization | React Flow + dagre |

> **Note**: Java Runtime (JRE) is required for local development (Pellet reasoner). Included automatically when using Docker.

## Key Learning Points

1. **Class Hierarchy & Inheritance** — `MozzarellaTopping → CheeseTopping → PizzaTopping`
2. **Object Properties** — `hasTopping`, `hasAllergen`, `hasSpiciness`
3. **Restrictions** — `some`, `only`, `value`
4. **Defined vs Primitive Class** — `VegetarianPizza` (equivalentClass) vs `Pizza` (subClassOf only)
5. **Disjoint Classes** — a topping cannot be both meat and vegetable
6. **Open World Assumption** — what is not stated is unknown, not false
7. **Closure Axiom** — must explicitly state "only these toppings exist" for vegetarian reasoning to work

## Project Structure

```
pizza-ontology/
├── ontology/pizza.ttl          # Main ontology (classes, properties, axioms)
├── backend/
│   ├── main.py                 # FastAPI server
│   ├── config.py               # Configuration (paths, CORS)
│   ├── dependencies.py         # FastAPI dependency injection
│   ├── reasoning/
│   │   ├── engine.py           # Core reasoning engine (owlready2)
│   │   ├── contradiction_detector.py  # Contradiction detector
│   │   ├── constants.py        # Ontology constants (class names, allergen map)
│   │   └── i18n.py             # Backend i18n (trace texts, allergen labels)
│   ├── models/schemas.py       # Pydantic schemas
│   ├── routers/                # API endpoints
│   └── tests/                  # pytest tests
├── frontend/
│   └── src/
│       ├── i18n/               # Frontend i18n (translations, context)
│       ├── components/         # React components
│       ├── hooks/              # Custom hooks
│       └── api/                # API client
├── Dockerfile                  # Backend Docker image
└── docker-compose.yml          # One-click deployment
```

## License

[MIT](LICENSE)

---

# Pizza Ontology Reasoner (한국어)

맨체스터 대학의 Pizza Ontology를 참고한 **OWL 온톨로지 추론 학습 프로젝트**.

토핑을 선택하면 OWL 추론기(Pellet)가 자동으로:
- **채식 피자** 여부를 분류
- **알러지 위험**을 추론
- 주문 요청의 **모순을 감지** ("매운 거 빼주세요" + 할라피뇨 추가)

RDF 그래프 뷰에서 **초록색 노드/엣지는 OWL 온톨로지에 의해 추론된 관계**를 나타내며, 명시적으로 선언된(asserted) 사실과 구별됩니다.

## 빠른 시작 (Docker)

Docker만 설치되어 있으면 한 줄로 실행:

```bash
docker compose up --build
```

- 프론트엔드: http://localhost:5173
- 백엔드 API: http://localhost:8000
- API 문서: http://localhost:8000/docs

## 빠른 시작 (로컬 개발)

**필수 요구사항**: Python 3.11+, Node.js 20+, Java Runtime (JRE)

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

## 언어 지원

영어(기본값)와 한국어를 모두 지원합니다. 헤더의 언어 전환 버튼을 클릭하여 변경할 수 있으며, 설정은 localStorage에 저장됩니다.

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
| 그래프 시각화 | React Flow + dagre |

> **참고**: 로컬 개발 시 Java Runtime(JRE)이 필요합니다 (Pellet 추론기 실행용). Docker 사용 시 자동 포함됩니다.

## 핵심 학습 포인트

1. **클래스 계층과 상속** — `MozzarellaTopping → CheeseTopping → PizzaTopping`
2. **Object Property** — `hasTopping`, `hasAllergen`, `hasSpiciness`
3. **제약조건 (Restrictions)** — `some`, `only`, `value`
4. **Defined vs Primitive Class** — `VegetarianPizza`(equivalentClass) vs `Pizza`(subClassOf만)
5. **Disjoint Classes** — 고기 토핑이면서 동시에 채소 토핑일 수 없음
6. **Open World Assumption** — 명시하지 않은 것은 "모른다"
7. **Closure Axiom** — "이 토핑들만 있다"를 명시해야 채식 추론이 동작

## 라이선스

[MIT](LICENSE)
