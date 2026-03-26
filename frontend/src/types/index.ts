// --- 토핑 관련 타입 ---

export interface ToppingInfo {
  name: string;
  label: string;
  spiciness: string;
  allergens: string[];
}

export interface ToppingCategory {
  label: string;
  toppings: ToppingInfo[];
}

export type ToppingHierarchy = Record<string, ToppingCategory>;

// --- RDF 트리플 타입 ---

export interface RdfTriple {
  subject: string;
  predicate: string;
  object: string;
}

// --- 추론 결과 타입 ---

export interface AllergenInfo {
  name: string;
  label: string;
  source: string;
}

export interface TraceStep {
  step: number;
  title: string;
  description: string;
  detail: string;
  concept: string;
}

export interface ClassifyResult {
  isVegetarian: boolean;
  isSpicy: boolean;
  isCheesy: boolean;
  isMeaty: boolean;
  allergens: AllergenInfo[];
  inferredTypes: string[];
  toppings: { name: string; label: string; spiciness: string }[];
  trace: TraceStep[];
  assertedTriples: RdfTriple[];
  inferredTriples: RdfTriple[];
}

// --- 모순 감지 타입 ---

export interface ContradictionInfo {
  type: "spiciness" | "vegetarian" | "allergen";
  message: string;
  messageKo: string;
  topping: string;
  detail: string;
}

export interface ContradictionResult {
  contradictions: ContradictionInfo[];
  hasContradictions: boolean;
}

// --- 사용자 선호도 ---

export interface UserPreference {
  excludeSpicy: boolean;
  vegetarian: boolean;
  allergenExclusions: string[];
}

// --- Named Pizza ---

export interface NamedPizza {
  name: string;
  label: string;
}
