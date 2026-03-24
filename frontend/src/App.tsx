import { useCallback, useEffect, useMemo, useState } from "react";
import { getToppings } from "./api/client";
import { useReasoning } from "./hooks/useReasoning";
import type { ToppingHierarchy, UserPreference } from "./types";
import "./App.css";

const CATEGORY_EMOJI: Record<string, string> = {
  CheeseTopping: "🧀",
  MeatTopping: "🥩",
  FishTopping: "🐟",
  VegetableTopping: "🥦",
  PepperTopping: "🌶️",
  NutTopping: "🥜",
  HerbSpiceTopping: "🌿",
  SauceTopping: "💧",
  FruitTopping: "🍍",
};

const SPICINESS_COLOR: Record<string, string> = {
  Mild: "#4caf50",
  Medium: "#ff9800",
  Hot: "#f44336",
};

const ALLERGEN_EMOJI: Record<string, string> = {
  GlutenAllergen: "🌾",
  DairyAllergen: "🧀",
  NutAllergen: "🥜",
  ShellfishAllergen: "🦐",
  FishAllergen: "🐟",
  NightshadeAllergen: "🍅",
};

const ALLERGEN_OPTIONS = [
  { id: "dairy", label: "🧀 유제품" },
  { id: "nut", label: "🥜 견과류" },
  { id: "fish", label: "🐟 생선" },
  { id: "shellfish", label: "🦐 갑각류" },
  { id: "nightshade", label: "🍅 가지과" },
];

function App() {
  const [hierarchy, setHierarchy] = useState<ToppingHierarchy>({});
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [preference, setPreference] = useState<UserPreference>({
    excludeSpicy: false,
    vegetarian: false,
    allergenExclusions: [],
  });
  const [initError, setInitError] = useState<string | null>(null);

  const selectedArray = useMemo(() => Array.from(selected), [selected]);
  const { classifyResult, contradictionResult, loading, error } = useReasoning(
    selectedArray,
    preference
  );

  useEffect(() => {
    getToppings()
      .then(setHierarchy)
      .catch((e) => setInitError(e.message));
  }, []);

  const toggleTopping = useCallback((name: string) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(name)) next.delete(name);
      else next.add(name);
      return next;
    });
  }, []);

  const clearAll = useCallback(() => {
    setSelected(new Set());
    setPreference({ excludeSpicy: false, vegetarian: false, allergenExclusions: [] });
  }, []);

  if (initError) {
    return (
      <div className="error-screen">
        <h2>❌ API 연결 실패</h2>
        <p>{initError}</p>
        <p>
          백엔드 서버를 먼저 실행해주세요:{" "}
          <code>uv run uvicorn backend.main:app --port 8001 --reload</code>
        </p>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🍕 Pizza Ontology Reasoner</h1>
        <p className="subtitle">
          OWL 온톨로지 기반 피자 추론 학습 도구 — 채식 분류, 알러지 추론, 모순 감지
        </p>
      </header>

      <div className="main-layout">
        {/* 왼쪽: 토핑 선택 */}
        <section className="panel topping-panel">
          <div className="panel-header">
            <h2>📋 토핑 선택</h2>
            <button className="btn-clear" onClick={clearAll}>초기화</button>
          </div>

          <div className="preference-section">
            <h3>⚙️ 주문 선호도</h3>
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={preference.excludeSpicy}
                onChange={(e) =>
                  setPreference((p) => ({ ...p, excludeSpicy: e.target.checked }))
                }
              />
              🌶️ 매운 거 빼주세요
            </label>
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={preference.vegetarian}
                onChange={(e) =>
                  setPreference((p) => ({ ...p, vegetarian: e.target.checked }))
                }
              />
              🌱 채식으로 해주세요
            </label>

            <div className="allergen-exclusions">
              <span className="allergen-title">⚠️ 알러지 제외:</span>
              {ALLERGEN_OPTIONS.map((opt) => (
                <label key={opt.id} className="checkbox-label small">
                  <input
                    type="checkbox"
                    checked={preference.allergenExclusions.includes(opt.id)}
                    onChange={(e) => {
                      setPreference((p) => ({
                        ...p,
                        allergenExclusions: e.target.checked
                          ? [...p.allergenExclusions, opt.id]
                          : p.allergenExclusions.filter((a) => a !== opt.id),
                      }));
                    }}
                  />
                  {opt.label}
                </label>
              ))}
            </div>
          </div>

          {Object.entries(hierarchy).map(([catName, catInfo]) => (
            <div key={catName} className="topping-category">
              <h3>
                {CATEGORY_EMOJI[catName] || "🍽️"} {catInfo.label}
              </h3>
              <div className="topping-grid">
                {catInfo.toppings.map((t) => (
                  <button
                    key={t.name}
                    className={`topping-chip ${selected.has(t.name) ? "selected" : ""}`}
                    onClick={() => toggleTopping(t.name)}
                  >
                    <span className="topping-name">{t.label}</span>
                    <span
                      className="spiciness-dot"
                      style={{ backgroundColor: SPICINESS_COLOR[t.spiciness] || "#999" }}
                      title={`매운맛: ${t.spiciness}`}
                    />
                  </button>
                ))}
              </div>
            </div>
          ))}
        </section>

        {/* 오른쪽: 추론 결과 */}
        <section className="panel result-panel">
          <h2>🧠 추론 결과</h2>

          {loading && <div className="loading">⏳ 추론 중...</div>}
          {error && <div className="error-msg">{error}</div>}

          {contradictionResult?.hasContradictions && (
            <div className="contradiction-section">
              <h3>🚨 모순 감지!</h3>
              <p className="contradiction-explain">
                온톨로지 추론을 통해 주문 요청에서 모순이 발견되었습니다.
              </p>
              {contradictionResult.contradictions.map((c, i) => (
                <div key={i} className={`contradiction-card ${c.type}`}>
                  <div className="contradiction-type">
                    {c.type === "spiciness" && "🌶️ 매운맛 모순"}
                    {c.type === "vegetarian" && "🌱 채식 모순"}
                    {c.type === "allergen" && "⚠️ 알러지 모순"}
                  </div>
                  <p className="contradiction-msg">{c.messageKo}</p>
                  <p className="contradiction-detail">{c.detail}</p>
                </div>
              ))}
            </div>
          )}

          {classifyResult && (
            <>
              <div className="badges">
                {classifyResult.isVegetarian && (
                  <span className="badge vegetarian">🌱 채식 피자</span>
                )}
                {classifyResult.isSpicy && (
                  <span className="badge spicy">🔥 매운 피자</span>
                )}
                {classifyResult.isCheesy && (
                  <span className="badge cheesy">🧀 치즈 피자</span>
                )}
                {classifyResult.isMeaty && (
                  <span className="badge meaty">🥩 고기 피자</span>
                )}
              </div>

              {classifyResult.inferredTypes.length > 0 && (
                <div className="inferred-section">
                  <h3>🏷️ 추론된 타입</h3>
                  <div className="type-list">
                    {classifyResult.inferredTypes.map((t) => (
                      <span key={t} className="type-tag">{t}</span>
                    ))}
                  </div>
                </div>
              )}

              <div className="allergen-section">
                <h3>⚠️ 알러지 정보</h3>
                {classifyResult.allergens.length === 0 ? (
                  <p className="no-allergen">감지된 알러지 없음</p>
                ) : (
                  <div className="allergen-list">
                    {classifyResult.allergens.map((a, i) => (
                      <div key={i} className="allergen-card">
                        <span className="allergen-emoji">
                          {ALLERGEN_EMOJI[a.name] || "⚠️"}
                        </span>
                        <div>
                          <strong>{a.label}</strong>
                          <span className="allergen-source"> ← {a.source}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {classifyResult.toppings.length > 0 && (
                <div className="selected-summary">
                  <h3>🍕 선택된 토핑</h3>
                  {classifyResult.toppings.map((t) => (
                    <div key={t.name} className="summary-topping">
                      <span>{t.label}</span>
                      <span
                        className="spiciness-label"
                        style={{ color: SPICINESS_COLOR[t.spiciness] || "#999" }}
                      >
                        {t.spiciness}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {/* 추론 트레이스 */}
              {classifyResult.trace && classifyResult.trace.length > 0 && (
                <div className="trace-section">
                  <h3>🔬 추론 과정 (단계별)</h3>
                  <p className="trace-explain">
                    추론기가 내부적으로 수행한 과정을 단계별로 보여줍니다.
                  </p>
                  {classifyResult.trace.map((t) => (
                    <div key={t.step} className="trace-step">
                      <div className="trace-header">
                        <span className="trace-number">Step {t.step}</span>
                        <span className="trace-title">{t.title}</span>
                        <span className="trace-concept">{t.concept}</span>
                      </div>
                      <p className="trace-description">{t.description}</p>
                      <pre className="trace-detail">{t.detail}</pre>
                    </div>
                  ))}
                </div>
              )}
            </>
          )}

          {selected.size === 0 && !loading && (
            <div className="empty-state">
              <p>👈 왼쪽에서 토핑을 선택하면 추론 결과가 여기에 표시됩니다</p>
              <div className="how-it-works">
                <h4>💡 어떻게 동작하나요?</h4>
                <ol>
                  <li>토핑을 선택하면 OWL 온톨로지에 피자 인스턴스가 생성됩니다</li>
                  <li>Pellet 추론기가 클래스 공리를 분석합니다</li>
                  <li>채식/매운맛/치즈 피자 등으로 자동 분류됩니다</li>
                  <li>토핑 계층에서 알러지 위험이 추론됩니다</li>
                  <li>선호도와 선택의 모순이 감지됩니다</li>
                </ol>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

export default App;
