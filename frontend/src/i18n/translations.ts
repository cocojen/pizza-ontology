export type Lang = "en" | "ko";

const translations = {
  en: {
    // 헤더
    title: "Pizza Ontology Reasoner",
    subtitle:
      "OWL ontology-based pizza reasoning tool — vegetarian classification, allergen inference, contradiction detection",

    // 토핑 패널
    toppingSelection: "Topping Selection",
    reset: "Reset",
    preferences: "Order Preferences",
    noSpicy: "No spicy toppings",
    vegetarianOption: "Vegetarian only",
    allergenExclusions: "Allergen exclusions:",
    spiciness: "Spiciness",

    // 알러겐 옵션
    dairy: "Dairy",
    nut: "Nuts",
    fish: "Fish",
    shellfish: "Shellfish",
    nightshade: "Nightshade",

    // 추론 결과 패널
    reasoningResults: "Reasoning Results",
    inferring: "Inferring...",

    // 모순 감지
    contradictionDetected: "Contradiction Detected!",
    contradictionExplain:
      "Contradictions were found in your order through ontology reasoning.",
    spicinessContradiction: "Spiciness Contradiction",
    vegetarianContradiction: "Vegetarian Contradiction",
    allergenContradiction: "Allergen Contradiction",

    // 분류 배지
    vegetarianPizza: "Vegetarian Pizza",
    spicyPizza: "Spicy Pizza",
    cheesyPizza: "Cheesy Pizza",
    meatyPizza: "Meaty Pizza",

    // 추론된 타입 & 알러겐
    inferredTypes: "Inferred Types",
    allergenInfo: "Allergen Information",
    noAllergens: "No allergens detected",
    selectedToppings: "Selected Toppings",

    // RDF 그래프
    rdfGraph: "RDF Graph",
    collapse: "Collapse",
    expand: "Expand",
    rdfGraphHint:
      "Green nodes/edges are relationships newly discovered by the reasoner",
    asserted: "Asserted",
    inferred: "Inferred",

    // 추론 트레이스
    reasoningTrace: "Reasoning Process (Step by Step)",
    traceExplain:
      "Shows the step-by-step process performed internally by the reasoner.",
    details: "Details",

    // 빈 상태
    emptyState: "Select toppings on the left to see reasoning results here",
    howItWorks: "How does it work?",
    step1: "Select toppings to create a pizza instance in the OWL ontology",
    step2: "The Pellet reasoner analyzes class axioms",
    step3: "Automatically classified as vegetarian/spicy/cheesy pizza",
    step4: "Allergen risks are inferred from the topping hierarchy",
    step5: "Contradictions between preferences and selections are detected",

    // 추론 버튼
    classifyButton: "Classify Pizza",

    // 에러
    apiError: "API Connection Failed",
    apiErrorMsg: "Please start the backend server first:",
    reasoningFailed: "Reasoning failed",
  },
  ko: {
    // 헤더
    title: "Pizza Ontology Reasoner",
    subtitle:
      "OWL 온톨로지 기반 피자 추론 학습 도구 — 채식 분류, 알러지 추론, 모순 감지",

    // 토핑 패널
    toppingSelection: "토핑 선택",
    reset: "초기화",
    preferences: "주문 선호도",
    noSpicy: "매운 거 빼주세요",
    vegetarianOption: "채식으로 해주세요",
    allergenExclusions: "알러지 제외:",
    spiciness: "매운맛",

    // 알러겐 옵션
    dairy: "유제품",
    nut: "견과류",
    fish: "생선",
    shellfish: "갑각류",
    nightshade: "가지과",

    // 추론 결과 패널
    reasoningResults: "추론 결과",
    inferring: "추론 중...",

    // 모순 감지
    contradictionDetected: "모순 감지!",
    contradictionExplain:
      "온톨로지 추론을 통해 주문 요청에서 모순이 발견되었습니다.",
    spicinessContradiction: "매운맛 모순",
    vegetarianContradiction: "채식 모순",
    allergenContradiction: "알러지 모순",

    // 분류 배지
    vegetarianPizza: "채식 피자",
    spicyPizza: "매운 피자",
    cheesyPizza: "치즈 피자",
    meatyPizza: "고기 피자",

    // 추론된 타입 & 알러겐
    inferredTypes: "추론된 타입",
    allergenInfo: "알러지 정보",
    noAllergens: "감지된 알러지 없음",
    selectedToppings: "선택된 토핑",

    // RDF 그래프
    rdfGraph: "RDF 그래프",
    collapse: "접기",
    expand: "펼치기",
    rdfGraphHint: "초록색 노드/선은 추론기가 새로 발견한 관계입니다",
    asserted: "원본 (Asserted)",
    inferred: "추론 (Inferred)",

    // 추론 트레이스
    reasoningTrace: "추론 과정 (단계별)",
    traceExplain:
      "추론기가 내부적으로 수행한 과정을 단계별로 보여줍니다.",
    details: "상세 보기",

    // 빈 상태
    emptyState:
      "왼쪽에서 토핑을 선택하면 추론 결과가 여기에 표시됩니다",
    howItWorks: "어떻게 동작하나요?",
    step1: "토핑을 선택하면 OWL 온톨로지에 피자 인스턴스가 생성됩니다",
    step2: "Pellet 추론기가 클래스 공리를 분석합니다",
    step3: "채식/매운맛/치즈 피자 등으로 자동 분류됩니다",
    step4: "토핑 계층에서 알러지 위험이 추론됩니다",
    step5: "선호도와 선택의 모순이 감지됩니다",

    // 추론 버튼
    classifyButton: "피자 추론하기",

    // 에러
    apiError: "API 연결 실패",
    apiErrorMsg: "백엔드 서버를 먼저 실행해주세요:",
    reasoningFailed: "추론 실패",
  },
} as const;

export type TranslationKey = keyof (typeof translations)["en"];

export default translations;
