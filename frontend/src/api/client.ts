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

const API_BASE = import.meta.env.VITE_API_BASE ?? "/api";

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, options);
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`API error (${res.status}): ${detail}`);
  }
  return res.json();
}

/** 토핑 계층 구조 조회 */
export async function getToppings(lang: string = "en"): Promise<ToppingHierarchy> {
  return fetchJson(`${API_BASE}/toppings?lang=${lang}`);
}

/** 이름 있는 피자 목록 조회 */
export async function getNamedPizzas(lang: string = "en"): Promise<NamedPizza[]> {
  return fetchJson(`${API_BASE}/pizzas/named?lang=${lang}`);
}

/** 피자 분류 추론 */
export async function classifyPizza(
  toppings: string[],
  lang: string = "en"
): Promise<ClassifyResult> {
  return fetchJson(`${API_BASE}/reasoning/classify?lang=${lang}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ toppings }),
  });
}

/** 모순 감지 */
export async function detectContradictions(
  toppings: string[],
  preference: UserPreference,
  lang: string = "en"
): Promise<ContradictionResult> {
  return fetchJson(`${API_BASE}/reasoning/contradictions?lang=${lang}`, {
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
