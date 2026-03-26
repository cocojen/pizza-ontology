import { useCallback, useEffect, useMemo, useState, Fragment } from "react";
import { getToppings } from "./api/client";
import { useReasoning } from "./hooks/useReasoning";
import { useI18n } from "./i18n";
import type { Lang } from "./i18n";
import RdfGraph from "./components/RdfGraph";
import type { ToppingHierarchy, UserPreference } from "./types";
import "./App.css";

const SPICINESS_COLOR: Record<string, string> = {
  Mild: "#4caf50",
  Medium: "#ff9800",
  Hot: "#f44336",
};

const ALLERGEN_OPTION_IDS = [
  "dairy", "nut", "fish", "shellfish", "nightshade",
] as const;


function App() {
  const { lang, setLang, t } = useI18n();
  const [hierarchy, setHierarchy] = useState<ToppingHierarchy>({});
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [preference, setPreference] = useState<UserPreference>({
    excludeSpicy: false,
    vegetarian: false,
    allergenExclusions: [],
  });
  const [initError, setInitError] = useState<string | null>(null);
  const [rdfOpen, setRdfOpen] = useState(true);

  const selectedArray = useMemo(() => Array.from(selected), [selected]);
  const { classifyResult, contradictionResult, loading, error, runReasoning } =
    useReasoning(selectedArray, preference, lang);

  useEffect(() => {
    getToppings(lang)
      .then(setHierarchy)
      .catch((e) => setInitError(e.message));
  }, [lang]);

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
        <h2>{t("apiError")}</h2>
        <p>{initError}</p>
        <p>
          {t("apiErrorMsg")}{" "}
          <code>uv run uvicorn backend.main:app --reload</code>
        </p>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-top">
          <h1>{t("title")}</h1>
          <div className="lang-switcher">
            <button
              className={`lang-btn ${lang === "en" ? "active" : ""}`}
              onClick={() => setLang("en")}
            >
              ENG
            </button>
            <button
              className={`lang-btn ${lang === "ko" ? "active" : ""}`}
              onClick={() => setLang("ko")}
            >
              KOR
            </button>
          </div>
        </div>
        <p className="subtitle">{t("subtitle")}</p>
      </header>

      <div className="main-layout">
        <section className="panel topping-panel">
          <div className="panel-header">
            <h2>{t("toppingSelection")}</h2>
            <button className="btn-clear" onClick={clearAll}>{t("reset")}</button>
          </div>

          <div className="preference-section">
            <h3>{t("preferences")}</h3>
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={preference.excludeSpicy}
                onChange={(e) =>
                  setPreference((p) => ({ ...p, excludeSpicy: e.target.checked }))
                }
              />
              {t("noSpicy")}
            </label>
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={preference.vegetarian}
                onChange={(e) =>
                  setPreference((p) => ({ ...p, vegetarian: e.target.checked }))
                }
              />
              {t("vegetarianOption")}
            </label>

            <div className="allergen-exclusions">
              <span className="allergen-title">{t("allergenExclusions")}</span>
              {ALLERGEN_OPTION_IDS.map((id) => (
                <label key={id} className="checkbox-label small">
                  <input
                    type="checkbox"
                    checked={preference.allergenExclusions.includes(id)}
                    onChange={(e) => {
                      setPreference((p) => ({
                        ...p,
                        allergenExclusions: e.target.checked
                          ? [...p.allergenExclusions, id]
                          : p.allergenExclusions.filter((a) => a !== id),
                      }));
                    }}
                  />
                  {t(id)}
                </label>
              ))}
            </div>
          </div>

          <button
            className="btn-classify"
            disabled={selected.size === 0 || loading}
            onClick={runReasoning}
          >
            {loading ? t("inferring") : t("classifyButton")}
          </button>

          {Object.entries(hierarchy).map(([catName, catInfo]) => (
            <div key={catName} className="topping-category">
              <h3>{catInfo.label}</h3>
              <div className="topping-grid">
                {catInfo.toppings.map((tp) => (
                  <button
                    key={tp.name}
                    className={`topping-chip ${selected.has(tp.name) ? "selected" : ""}`}
                    onClick={() => toggleTopping(tp.name)}
                  >
                    <span className="topping-name">{tp.label}</span>
                    <span
                      className="spiciness-dot"
                      style={{ backgroundColor: SPICINESS_COLOR[tp.spiciness] || "#999" }}
                      title={`${t("spiciness")}: ${tp.spiciness}`}
                    />
                  </button>
                ))}
              </div>
            </div>
          ))}
        </section>

        <section className="panel result-panel">
          <h2>{t("reasoningResults")}</h2>

          {loading && <div className="loading">{t("inferring")}</div>}
          {error && <div className="error-msg">{error}</div>}

          {contradictionResult?.hasContradictions && (
            <div className="contradiction-section">
              <h3>{t("contradictionDetected")}</h3>
              <p className="contradiction-explain">
                {t("contradictionExplain")}
              </p>
              {contradictionResult.contradictions.map((c, i) => (
                <div key={i} className={`contradiction-card ${c.type}`}>
                  <div className="contradiction-type">
                    {c.type === "spiciness" && t("spicinessContradiction")}
                    {c.type === "vegetarian" && t("vegetarianContradiction")}
                    {c.type === "allergen" && t("allergenContradiction")}
                  </div>
                  <p className="contradiction-msg">
                    {lang === "ko" ? c.messageKo : c.message}
                  </p>
                  <p className="contradiction-detail">{c.detail}</p>
                </div>
              ))}
            </div>
          )}

          {classifyResult && (
            <>
              <div className="badges">
                {classifyResult.isVegetarian && (
                  <span className="badge vegetarian">{t("vegetarianPizza")}</span>
                )}
                {classifyResult.isSpicy && (
                  <span className="badge spicy">{t("spicyPizza")}</span>
                )}
                {classifyResult.isCheesy && (
                  <span className="badge cheesy">{t("cheesyPizza")}</span>
                )}
                {classifyResult.isMeaty && (
                  <span className="badge meaty">{t("meatyPizza")}</span>
                )}
              </div>

              {classifyResult.inferredTypes.length > 0 && (
                <div className="inferred-section">
                  <h3>{t("inferredTypes")}</h3>
                  <div className="type-list">
                    {classifyResult.inferredTypes.map((tp) => (
                      <span key={tp} className="type-tag">{tp}</span>
                    ))}
                  </div>
                </div>
              )}

              {classifyResult.assertedTriples && classifyResult.assertedTriples.length > 0 && (
                <div className="rdf-compare-section">
                  <div className="panel-header">
                    <h3>{t("rdfGraph")}</h3>
                    <button className="rdf-toggle" onClick={() => setRdfOpen(!rdfOpen)}>
                      {rdfOpen ? t("collapse") : t("expand")}
                    </button>
                  </div>
                  {rdfOpen && (
                    <RdfGraph
                      assertedTriples={classifyResult.assertedTriples}
                      inferredTriples={classifyResult.inferredTriples}
                    />
                  )}
                </div>
              )}

              <div className="allergen-section">
                <h3>{t("allergenInfo")}</h3>
                {classifyResult.allergens.length === 0 ? (
                  <p className="no-allergen">{t("noAllergens")}</p>
                ) : (
                  <div className="allergen-list">
                    {classifyResult.allergens.map((a, i) => (
                      <div key={i} className="allergen-card">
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
                  <h3>{t("selectedToppings")}</h3>
                  {classifyResult.toppings.map((tp) => (
                    <div key={tp.name} className="summary-topping">
                      <span>{tp.label}</span>
                      <span
                        className="spiciness-label"
                        style={{ color: SPICINESS_COLOR[tp.spiciness] || "#999" }}
                      >
                        {tp.spiciness}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {classifyResult.trace && classifyResult.trace.length > 0 && (
                <div className="trace-section">
                  <h3>{t("reasoningTrace")}</h3>
                  <p className="trace-explain">
                    {t("traceExplain")}
                  </p>
                  <div className="trace-timeline">
                    {classifyResult.trace.map((step) => {
                      const stepColor =
                        step.step <= 3 ? "#1e88e5" :
                        step.step === 4 ? "#757575" :
                        step.step === 5 ? "#7b1fa2" :
                        "#4caf50";

                      return (
                        <div key={step.step} className="trace-timeline-item">
                          <div className="trace-timeline-rail">
                            <span
                              className="trace-timeline-dot"
                              style={{ background: stepColor, boxShadow: `0 0 0 3px ${stepColor}33` }}
                            >
                              {step.step}
                            </span>
                            {step.step < classifyResult.trace.length && (
                              <span className="trace-timeline-line" />
                            )}
                          </div>
                          <div
                            className="trace-timeline-content"
                            style={{ borderLeftColor: stepColor }}
                          >
                            <div className="trace-header">
                              <span className="trace-title">{step.title}</span>
                              <span
                                className="trace-concept"
                                style={{
                                  background: `${stepColor}18`,
                                  color: stepColor,
                                }}
                              >
                                {step.concept}
                              </span>
                            </div>
                            <p className="trace-description">{step.description}</p>
                            {step.detail && (
                              <details className="trace-details-toggle">
                                <summary style={{ color: stepColor }}>{t("details")}</summary>
                                <div className="trace-detail-parsed">
                                  {step.detail.split("\n").map((line, li) => {
                                    const isSuccess = line.includes("\u2705");
                                    const isFail = line.includes("\u274C");
                                    const lineClass = isSuccess
                                      ? "trace-line-success"
                                      : isFail
                                      ? "trace-line-fail"
                                      : "";
                                    return (
                                      <Fragment key={li}>
                                        <span className={`trace-detail-line ${lineClass}`}>
                                          {line}
                                        </span>
                                        {"\n"}
                                      </Fragment>
                                    );
                                  })}
                                </div>
                              </details>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </>
          )}

          {selected.size === 0 && !loading && (
            <div className="empty-state">
              <p>{t("emptyState")}</p>
              <div className="how-it-works">
                <h4>{t("howItWorks")}</h4>
                <ol>
                  <li>{t("step1")}</li>
                  <li>{t("step2")}</li>
                  <li>{t("step3")}</li>
                  <li>{t("step4")}</li>
                  <li>{t("step5")}</li>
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
