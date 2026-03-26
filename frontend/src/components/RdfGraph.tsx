import { useMemo } from "react";
import {
  ReactFlow,
  ReactFlowProvider,
  Background,
  Controls,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { buildGraphData } from "../utils/rdfGraph";
import { useI18n } from "../i18n";
import type { RdfTriple } from "../types";

interface RdfGraphProps {
  assertedTriples: RdfTriple[];
  inferredTriples: RdfTriple[];
}

function RdfGraphInner({ assertedTriples, inferredTriples }: RdfGraphProps) {
  const { t } = useI18n();
  const { nodes, edges } = useMemo(
    () => buildGraphData(assertedTriples, inferredTriples),
    [assertedTriples, inferredTriples]
  );

  return (
    <div className="rdf-graph-container">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        fitView
        nodesDraggable
        nodesConnectable={false}
        proOptions={{ hideAttribution: true }}
        minZoom={0.3}
        maxZoom={2}
      >
        <Background />
        <Controls showInteractive={false} />
      </ReactFlow>
      <p className="rdf-graph-hint">
        {t("rdfGraphHint")}
      </p>
      <div className="rdf-graph-legend">
        <span className="legend-item">
          <span className="legend-line legend-asserted" />
          {t("asserted")}
        </span>
        <span className="legend-item">
          <span className="legend-line legend-inferred" />
          {t("inferred")}
        </span>
      </div>
    </div>
  );
}

export default function RdfGraph(props: RdfGraphProps) {
  return (
    <ReactFlowProvider>
      <RdfGraphInner {...props} />
    </ReactFlowProvider>
  );
}
