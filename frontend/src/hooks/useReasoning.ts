/**
 * 추론 API 커스텀 훅
 *
 * "피자 추론하기" 버튼 클릭 시 수동으로 API를 호출하여
 * 분류 결과와 모순 감지 결과를 가져온다.
 */

import { useCallback, useState } from "react";
import { classifyPizza, detectContradictions } from "../api/client";
import type {
  ClassifyResult,
  ContradictionResult,
  UserPreference,
} from "../types";
import type { Lang } from "../i18n";

export function useReasoning(
  selectedToppings: string[],
  preference: UserPreference,
  lang: Lang
) {
  const [classifyResult, setClassifyResult] = useState<ClassifyResult | null>(
    null
  );
  const [contradictionResult, setContradictionResult] =
    useState<ContradictionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runReasoning = useCallback(async () => {
    if (selectedToppings.length === 0) {
      setClassifyResult(null);
      setContradictionResult(null);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const [classify, contradictions] = await Promise.all([
        classifyPizza(selectedToppings, lang),
        detectContradictions(selectedToppings, preference, lang),
      ]);
      setClassifyResult(classify);
      setContradictionResult(contradictions);
    } catch (e) {
      const fallbackMsg = lang === "ko" ? "추론 실패" : "Reasoning failed";
      setError(e instanceof Error ? e.message : fallbackMsg);
    } finally {
      setLoading(false);
    }
  }, [selectedToppings, preference, lang]);

  return { classifyResult, contradictionResult, loading, error, runReasoning };
}
