import dagre from "@dagrejs/dagre";
import type { Node, Edge } from "@xyflow/react";
import type { RdfTriple } from "../types";

// 노드 라벨 정제: URI/접두사 제거, 인덱스 제거, 긴 이름 축약
export function formatNodeLabel(raw: string): string {
  // URI → 로컬 이름 추출
  let label = raw;
  if (label.includes("#")) label = label.split("#").pop()!;
  if (label.includes("/")) label = label.split("/").pop()!;

  // 토핑 인덱스 접두사 제거: topping_0_PepperoniSausageTopping → PepperoniSausageTopping
  label = label.replace(/^topping_\d+_/, "");

  // "Topping" 접미사 제거
  label = label.replace(/Topping$/, "");

  // 카멜케이스를 공백으로 분리
  label = label.replace(/([a-z])([A-Z])/g, "$1 $2");

  // 너무 긴 라벨 축약
  if (label.length > 24) {
    label = label.slice(0, 22) + "...";
  }

  return label;
}

// predicate 라벨 정제
function formatEdgeLabel(raw: string): string {
  let label = raw;
  if (label.includes("#")) label = label.split("#").pop()!;
  if (label.includes("/")) label = label.split("/").pop()!;
  return label;
}

export interface GraphData {
  nodes: Node[];
  edges: Edge[];
}

// RDF 트리플 → React Flow 노드/엣지 변환 + dagre 레이아웃
export function buildGraphData(
  assertedTriples: RdfTriple[],
  inferredTriples: RdfTriple[]
): GraphData {
  // asserted 트리플 Set (비교용)
  const assertedKeys = new Set(
    assertedTriples.map((t) => `${t.subject}|${t.predicate}|${t.object}`)
  );

  // 모든 트리플 합치기 (중복 제거)
  const allTripleKeys = new Set<string>();
  const allTriples: (RdfTriple & { inferred: boolean })[] = [];

  for (const t of assertedTriples) {
    const key = `${t.subject}|${t.predicate}|${t.object}`;
    if (!allTripleKeys.has(key)) {
      allTripleKeys.add(key);
      allTriples.push({ ...t, inferred: false });
    }
  }

  for (const t of inferredTriples) {
    const key = `${t.subject}|${t.predicate}|${t.object}`;
    if (!allTripleKeys.has(key)) {
      allTripleKeys.add(key);
      allTriples.push({ ...t, inferred: !assertedKeys.has(key) });
    }
  }

  // 고유 노드 추출 + 추론 여부 판별
  const nodeIds = new Map<string, { inferred: boolean }>();

  for (const t of allTriples) {
    if (!nodeIds.has(t.subject)) {
      nodeIds.set(t.subject, { inferred: t.inferred });
    } else if (!t.inferred) {
      // asserted 트리플에 등장하면 추론 아님으로 표시
      nodeIds.get(t.subject)!.inferred = false;
    }

    if (!nodeIds.has(t.object)) {
      nodeIds.set(t.object, { inferred: t.inferred });
    } else if (!t.inferred) {
      nodeIds.get(t.object)!.inferred = false;
    }
  }

  // dagre 그래프 생성
  const g = new dagre.graphlib.Graph();
  g.setGraph({ rankdir: "TB", nodesep: 60, ranksep: 80, edgesep: 30 });
  g.setDefaultEdgeLabel(() => ({}));

  const NODE_WIDTH = 160;
  const NODE_HEIGHT = 40;

  for (const [id] of nodeIds) {
    g.setNode(id, { width: NODE_WIDTH, height: NODE_HEIGHT });
  }

  for (const t of allTriples) {
    g.setEdge(t.subject, t.object);
  }

  dagre.layout(g);

  // React Flow 노드 생성
  const nodes: Node[] = [];
  for (const [id, meta] of nodeIds) {
    const pos = g.node(id);
    nodes.push({
      id,
      data: { label: formatNodeLabel(id) },
      position: { x: pos.x - NODE_WIDTH / 2, y: pos.y - NODE_HEIGHT / 2 },
      style: meta.inferred
        ? {
            background: "rgba(76, 175, 80, 0.12)",
            border: "2px solid #4caf50",
            borderRadius: "8px",
            padding: "8px 12px",
            fontSize: "13px",
            fontWeight: 600,
            color: "#2e7d32",
          }
        : {
            background: "#e3f2fd",
            border: "2px solid #1e88e5",
            borderRadius: "8px",
            padding: "8px 12px",
            fontSize: "13px",
            fontWeight: 600,
            color: "#1565c0",
          },
    });
  }

  // React Flow 엣지 생성
  const edges: Edge[] = allTriples.map((t, i) => ({
    id: `e-${i}`,
    source: t.subject,
    target: t.object,
    label: formatEdgeLabel(t.predicate),
    style: { stroke: t.inferred ? "#4caf50" : "#1e88e5", strokeWidth: 2 },
    labelStyle: {
      fontSize: 11,
      fill: t.inferred ? "#4caf50" : "#1e88e5",
      fontWeight: t.inferred ? 600 : 400,
    },
    labelBgStyle: {
      fill: "#ffffff",
      fillOpacity: 0.85,
    },
    animated: t.inferred,
  }));

  return { nodes, edges };
}
