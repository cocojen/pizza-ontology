/**
 * 추론 API 커스텀 훅
 *
 * 토핑 선택이 바뀔 때마다 디바운스로 API를 호출하여
 * 분류 결과와 모순 감지 결과를 실시간으로 가져온다.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { classifyPizza, detectContradictions } from "../api/client";
import type {
  ClassifyResult,
  ContradictionResult,
  UserPreference,
} from "../types";
import type { Lang } from "../i18n";

const DEBOUNCE_MS = 400;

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

  const timerRef = useRef<ReturnType<typeof setTimeout>>(undefined);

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

  useEffect(() => {
    clearTimeout(timerRef.current);
    timerRef.current = setTimeout(runReasoning, DEBOUNCE_MS);
    return () => clearTimeout(timerRef.current);
  }, [runReasoning]);

  return { classifyResult, contradictionResult, loading, error };
}
