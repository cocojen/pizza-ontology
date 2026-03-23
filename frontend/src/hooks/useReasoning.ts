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

const DEBOUNCE_MS = 400;

export function useReasoning(
  selectedToppings: string[],
  preference: UserPreference
) {
  const [classifyResult, setClassifyResult] = useState<ClassifyResult | null>(
    null
  );
  const [contradictionResult, setContradictionResult] =
    useState<ContradictionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const timerRef = useRef<ReturnType<typeof setTimeout>>();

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
        classifyPizza(selectedToppings),
        detectContradictions(selectedToppings, preference),
      ]);
      setClassifyResult(classify);
      setContradictionResult(contradictions);
    } catch (e) {
      setError(e instanceof Error ? e.message : "추론 실패");
    } finally {
      setLoading(false);
    }
  }, [selectedToppings, preference]);

  useEffect(() => {
    clearTimeout(timerRef.current);
    timerRef.current = setTimeout(runReasoning, DEBOUNCE_MS);
    return () => clearTimeout(timerRef.current);
  }, [runReasoning]);

  return { classifyResult, contradictionResult, loading, error };
}
