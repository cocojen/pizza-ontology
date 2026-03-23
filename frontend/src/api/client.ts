/**
 * 피자 온톨로지 API 클라이언트
 */

import type {
  ClassifyResult,
  ContradictionResult,
  NamedPizza,
  ToppingHierarchy,
  UserPreference,
} from "../types";

const API_BASE = "http://localhost:8001/api";

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, options);
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`API 오류 (${res.status}): ${detail}`);
  }
  return res.json();
}

/** 토핑 계층 구조 조회 */
export async function getToppings(): Promise<ToppingHierarchy> {
  return fetchJson(`${API_BASE}/toppings`);
}

/** 이름 있는 피자 목록 조회 */
export async function getNamedPizzas(): Promise<NamedPizza[]> {
  return fetchJson(`${API_BASE}/pizzas/named`);
}

/** 피자 분류 추론 */
export async function classifyPizza(
  toppings: string[]
): Promise<ClassifyResult> {
  return fetchJson(`${API_BASE}/reasoning/classify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ toppings }),
  });
}

/** 모순 감지 */
export async function detectContradictions(
  toppings: string[],
  preference: UserPreference
): Promise<ContradictionResult> {
  return fetchJson(`${API_BASE}/reasoning/contradictions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      toppings,
      exclude_spicy: preference.excludeSpicy,
      exclude_meat: false,
      vegetarian: preference.vegetarian,
      allergen_exclusions: preference.allergenExclusions,
    }),
  });
}
