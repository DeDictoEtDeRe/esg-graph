import { useEffect, useMemo, useRef, useState } from "react";
import cytoscape, { type Core, type StylesheetJsonBlock, type BaseLayoutOptions } from "cytoscape";
import { useTranslation } from "react-i18next";
import i18n from "./i18n";
import { fetchGraph, fetchNodeDetail, type GraphNode, type GraphEdge, type NodeDetail } from "./api";

type Lang = "en" | "zh-TW";

const typeColors: Record<string, string> = {
  Jurisdiction: "#4f83cc",
  Organization: "#e08e45",
  Framework: "#82ca9d",
  Standard: "#c78ac9",
  EmissionCategory: "#f2c94c",
  GHGScope: "#ff6b6b",
  Requirement: "#577590",
  Recommendation: "#2a9d8f",
  Evidence: "#b5838d",
  EmissionFactor: "#6d6875",
  DisclosureFormat: "#74c69d",
};

// Map a node type to a Cytoscape class name (lowercase, no spaces).
function typeClass(type: string): string {
  return type.toLowerCase();
}

// Spread every node across the canvas so the linkages (edges) are clearly
// visible. "cose-bilkent" (bundled with Cytoscape) uses a physics simulation
// with strong node separation, so even sparsely-connected graphs end up
// spread out and their edges have real length to render on.
function pickLayout(): object {
  const plugins = Object.keys(cytoscape);
  if (plugins.includes("cose-bilkent")) {
    return {
      name: "cose-bilkent",
      animate: false,
      padding: 80,
      nodeSeparation: 350,
      edgeWeightInfl: 60,
      gravity: 0.2,
      gravityRange: 1.0,
      gravityCentral: 0.08,
    };
  }
  // Fallback if the bundled plugin is missing
  return {
    name: "cose",
    animate: false,
    padding: 60,
    nodeRepulsion: 25000,
    idealEdgeLength: 220,
    edgeElasticity: 250,
    nodeOverlap: 30,
    gravity: 0.8,
    randomize: true,
    numIter: 5000,
    refresh: 0,
  };
}

// CJK-capable font stack so Traditional Chinese graph labels render with a
// proper font instead of falling back to a Latin one.
const cjkFontFamily = '"PingFang TC", "Microsoft JhengHei", "Noto Sans TC", sans-serif';

// Distinct line colour per typed relationship so the linkages read at a glance.
const relColors: Record<string, string> = {
  BELONGS_TO: "#2e7d4f",
  DEFINED_BY: "#8a4d94",
  REQUIRED_BY: "#c11f2b",
  RECOMMENDED_BY: "#b8860b",
  APPLIES_TO: "#2c5c8a",
  VALID_IN: "#a85a15",
  EFFECTIVE_FROM: "#3f8a5c",
  SUPERSEDES: "#8a4a4a",
  IMPLEMENTS: "#3d5a80",
  MEASURED_BY: "#4a4a5a",
  REPORTED_UNDER: "#5a4fa5",
  CALCULATED_FROM: "#1a6b5f",
  ASSURED_BY: "#a54a80",
};

// Build the Cytoscape stylesheet with per-type colours and a label background
// so text stays legible even when neighbouring nodes sit close together.
function buildStyles(): StylesheetJsonBlock[] {
  const base: StylesheetJsonBlock[] = [
    {
      selector: "node",
      style: {
        label: "data(label)",
        "text-valign": "bottom",
        "text-halign": "center",
        color: "#1a1a2e",
        "font-size": 10,
        "font-family": cjkFontFamily,
        width: 22,
        height: 22,
        "background-color": "#4f83cc",
        "background-opacity": 0.9,
        "text-background-color": "#ffffff",
        "text-background-opacity": 0.95,
        "text-background-padding": "3px",
        "text-background-shape": "roundrectangle",
        "text-outline-width": "2px",
        "text-outline-color": "#ffffff",
      },
    },
    {
      selector: "edge",
      style: {
        width: 3,
        "line-color": "#5b617a",
        "curve-style": "straight",
        "target-arrow-shape": "triangle",
        "target-arrow-color": "#5b617a",
        "target-arrow-scale": 1.6,
        label: "data(label)",
        "font-size": 9,
        "font-family": cjkFontFamily,
        color: "#2a2a35",
        "text-background-color": "#ffffff",
        "text-background-opacity": 0.95,
        "text-background-padding": "2px",
        "text-background-shape": "roundrectangle",
      },
    },
    {
      selector: "edge:selected",
      style: {
        width: 3.5,
        "line-color": "#e63946",
        "target-arrow-color": "#e63946",
        color: "#e63946",
        "text-background-color": "#fff",
      },
    },
    {
      selector: "edge.emphasized",
      style: {
        width: 3.5,
        "line-color": "#4f83cc",
        "target-arrow-color": "#4f83cc",
        color: "#16213e",
        "text-background-color": "#fff",
      },
    },
    {
      selector: "edge.faded",
      style: {
        "line-color": "#e3e4ea",
        "target-arrow-color": "#e3e4ea",
        "label": "",
      },
    },
    {
      selector: "node:selected",
      style: { "background-color": "#e63946", width: 30, height: 30 },
    },
    {
      selector: "node.faded",
      style: { "background-opacity": 0.25, "text-background-opacity": 0.4 },
    },
    {
      selector: "node.emphasized",
      style: { width: 28, height: 28 },
    },
  ];
  const perType: StylesheetJsonBlock[] = Object.entries(typeColors).map(([type, color]) => ({
    selector: `node.${typeClass(type)}`,
    style: { "background-color": color },
  }));
  const perRel: StylesheetJsonBlock[] = Object.entries(relColors).map(([rel, color]) => ({
    selector: `edge.rel-${rel.toLowerCase().replace(/_/g, "-")}`,
    style: {
      "line-color": color,
      "target-arrow-color": color,
      color,
    },
  }));
  return [...base, ...perType, ...perRel];
}

export default function App() {
  const { t, i18n: i18nObj } = useTranslation();
  const rawLang = (i18nObj.language || "en").toLowerCase(); const lang: Lang = rawLang.startsWith("zh") ? "zh-TW" : "en";
  const cyRef = useRef<Core | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [graph, setGraph] = useState<{ nodes: GraphNode[]; edges: GraphEdge[] }>({
    nodes: [],
    edges: [],
  });
  const [detail, setDetail] = useState<NodeDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [typeFilter, setTypeFilter] = useState("");
  const [pillarFilter, setPillarFilter] = useState("");

  const allTypes = useMemo(
    () => Array.from(new Set(graph.nodes.map((n) => n.type))).sort(),
    [graph.nodes]
  );
  const allPillars = useMemo(
    () => Array.from(new Set(graph.nodes.map((n) => n.pillar).filter((p): p is string => !!p))).sort(),
    [graph.nodes]
  );

  // Keep the <html lang> attribute in sync with the active language so
  // screen readers, CSS, and spell-checkers treat the page correctly.
  useEffect(() => {
    document.documentElement.lang = lang === "zh-TW" ? "zh-TW" : "en";
  }, [lang]);

  // Load the full graph whenever the language changes.
  useEffect(() => {
    setLoading(true);
    fetchGraph(lang)
      .then(setGraph)
      .catch(() => setGraph({ nodes: [], edges: [] }))
      .finally(() => setLoading(false));
  }, [lang]);

  // (Re)build the Cytoscape instance when the node set or filters change.
  useEffect(() => {
    if (!containerRef.current) return;
    const visible = graph.nodes.filter(
      (n) =>
        (!typeFilter || n.type === typeFilter) &&
        (!pillarFilter || (n.pillar ?? "") === pillarFilter)
    );
    const elementSet = new Set(visible.map((n) => n.slug));
    const edges = graph.edges.filter((e) => elementSet.has(e[0]) && elementSet.has(e[1]));

    const cy = cytoscape({
      container: containerRef.current,
      elements: [
        ...visible.map((n) => ({
          data: { id: n.slug, label: n.name, type: n.type },
          classes: typeClass(n.type),
        })),
        ...edges.map((e, i) => ({
          data: {
            id: `e${i}`,
            source: e[0],
            target: e[1],
            // Localized edge label (falls back to the raw token when no key
            // exists, so unknown relationship types still display).
            label: t(`rel.${e[2]}`, { defaultValue: e[2] }),
          },
          classes: `rel-${e[2].toLowerCase().replace(/_/g, "-")}`,
        })),
      ],
      style: buildStyles(),
      layout: pickLayout() as BaseLayoutOptions,
    });
    cyRef.current = cy;

    // Run the layout once and zoom to fit so the whole graph is visible.
    cy.layout(pickLayout() as BaseLayoutOptions).run();
    cy.fit(undefined, 40);

    // Hover a node: emphasize its connected linkages, fade everything else.
    cy.on("mouseover", "node", (evt) => {
      const node = evt.target;
      const nbs = node.closedNeighborhood();
      cy.nodes().addClass("faded");
      cy.edges().addClass("faded");
      nbs.nodes().removeClass("faded");
      nbs.edges().removeClass("faded").addClass("emphasized");
    });
    cy.on("mouseout", "node", () => {
      cy.nodes().removeClass("faded");
      cy.edges().removeClass("faded").removeClass("emphasized");
    });

    // Click a linkage to highlight just that relationship.
    cy.on("tap", "edge", (evt) => {
      cy.elements().unselect();
      evt.target.select();
    });

    cy.on("tap", "node", (evt) => {
      const node = evt.target;
      cy.elements().unselect();
      node.select();
      const slug = node.data("id") as string;
      fetchNodeDetail(slug, lang).then(setDetail).catch(() => setDetail(null));
    });
    cy.on("tap", (evt) => {
      if (evt.target === cy) {
        cy.elements().unselect();
        setDetail(null);
      }
    });

    return () => {
      cy.destroy();
      cyRef.current = null;
    };
  }, [graph.nodes, graph.edges, typeFilter, pillarFilter, lang]);

  const classificationKey: Record<string, string> = {
    MANDATORY: "mandatory",
    RECOMMENDED: "recommended",
    VOLUNTARY: "voluntary",
    NOT_APPLICABLE: "notApplicable",
  };

  return (
    <div style={{ display: "flex", height: "100vh", fontFamily: "system-ui, sans-serif" }}>
      {/* Left: graph */}
      <div lang={lang === "zh-TW" ? "zh-TW" : "en"} style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        <header
          style={{
            position: "relative",
            zIndex: 10,
            padding: "12px 16px",
            background: "#16213e",
            color: "white",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 12,
          }}
        >
          <h1 style={{ fontSize: 18, margin: 0 }}>{t("title")}</h1>
          <div style={{ display: "flex", gap: 8, alignItems: "center", position: "relative", zIndex: 20, pointerEvents: "auto" }}>
            <label style={{ fontSize: 12, opacity: 0.8 }}>{t("language")}</label>
            <button
              type="button"
              onClick={() => i18n.changeLanguage("en")}
              style={{
                cursor: "pointer",
                pointerEvents: "auto",
                padding: "4px 10px",
                borderRadius: 6,
                border: "1px solid #577590",
                background: lang === "en" ? "#577590" : "transparent",
                color: "white",
              }}
            >
              {t("english")}
            </button>
            <button
              type="button"
              onClick={() => i18n.changeLanguage("zh-TW")}
              style={{
                cursor: "pointer",
                pointerEvents: "auto",
                padding: "4px 10px",
                borderRadius: 6,
                border: "1px solid #577590",
                background: lang === "zh-TW" ? "#577590" : "transparent",
                color: "white",
              }}
            >
              {t("traditionalChinese")}
            </button>
          </div>
        </header>

        <div style={{ padding: 12, background: "#f5f6fa", borderBottom: "1px solid #ddd" }}>
          <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "center" }}>
            <span style={{ fontSize: 13, fontWeight: 600 }}>{t("filters")}</span>
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              style={{ padding: 4, borderRadius: 6, border: "1px solid #ccc" }}
            >
              <option value="">{t("allTypes")}</option>
              {allTypes.map((tp) => (
                <option key={tp} value={tp}>
                  {tp}
                </option>
              ))}
            </select>
            <select
              value={pillarFilter}
              onChange={(e) => setPillarFilter(e.target.value)}
              style={{ padding: 4, borderRadius: 6, border: "1px solid #ccc" }}
            >
              <option value="">{t("allPillars")}</option>
              {allPillars.map((p) => (
                <option key={p} value={p}>
                  {t(p.toLowerCase())}
                </option>
              ))}
            </select>
          </div>

          {/* Node type legend */}
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center", marginTop: 8 }}>
            <span style={{ fontSize: 11, fontWeight: 600, color: "#555" }}>{t("nodeTypes")}</span>
            {Object.entries(typeColors).map(([type, color]) => (
              <span key={type} style={{ fontSize: 10, color: "#555", display: "inline-flex", alignItems: "center", gap: 4 }}>
                <span style={{ width: 10, height: 10, background: color, borderRadius: "50%", display: "inline-block" }} />
                {t("node." + type)}
              </span>
            ))}
          </div>

          {/* Linkage (relationship) legend */}
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center", marginTop: 6 }}>
            <span style={{ fontSize: 11, fontWeight: 600, color: "#555" }}>{t("linkages")}</span>
            {Object.entries(relColors).map(([rel, color]) => (
              <span key={rel} style={{ fontSize: 10, color: "#555", display: "inline-flex", alignItems: "center", gap: 4 }}>
                <span style={{ width: 18, height: 3, background: color, display: "inline-block", borderRadius: 2 }} />
                {t("rel." + rel)}
              </span>
            ))}
          </div>
        </div>

        <div
          ref={containerRef}
          lang={lang === "zh-TW" ? "zh-TW" : "en"}
          style={{
            flex: 1,
            position: "relative",
            minHeight: 480,
            height: "100%",
            width: "100%",
            overflow: "hidden",
          }}
        />
      </div>

      {/* Right: detail panel */}
      <aside
        lang={lang === "zh-TW" ? "zh-TW" : "en"}
        style={{
          width: 320,
          borderLeft: "1px solid #ddd",
          padding: 16,
          background: "#fff",
          overflowY: "auto",
        }}
      >
        <h2 style={{ fontSize: 15, margin: "0 0 12px", color: "#16213e" }}>{t("nodeDetail")}</h2>
        {loading && <div style={{ color: "#888", fontSize: 13 }}>{t("loading")}</div>}
        {!detail && !loading && <div style={{ color: "#888", fontSize: 13 }}>{t("noNode")}</div>}
        {detail && (
          <div>
            <h3 style={{ fontSize: 16, margin: "0 0 4px" }}>{detail.name}</h3>
            <div style={{ fontSize: 12, color: "#888", marginBottom: 12 }}>
              {detail.type} · {detail.pillar ? t(detail.pillar.toLowerCase()) : "—"}
            </div>

            {detail.contexts.length > 0 && (
              <div style={{ marginBottom: 16 }}>
                <h4 style={{ fontSize: 13, margin: "0 0 6px" }}>{t("classification")}</h4>
                {detail.contexts.map((c, i) => (
                  <div
                    key={i}
                    style={{
                      fontSize: 12,
                      padding: 6,
                      background: c.classification === "MANDATORY" ? "#fdecea" : "#f1f3f5",
                      borderRadius: 6,
                      marginBottom: 4,
                    }}
                  >
                    <strong>{t(classificationKey[c.classification] ?? c.classification)}</strong>{" "}
                    · {c.jurisdiction} · {c.reporting_period}
                    {c.deadline && ` · ${t("deadline")}: ${c.deadline}`}
                  </div>
                ))}
              </div>
            )}

            <h4 style={{ fontSize: 13, margin: "0 0 6px" }}>{t("neighbours")}</h4>
            {detail.neighbours.length === 0 ? (
              <div style={{ fontSize: 12, color: "#aaa" }}>—</div>
            ) : (
              <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
                {detail.neighbours.map((n, i) => (
                  <li
                    key={i}
                    style={{
                      fontSize: 12,
                      padding: "4px 6px",
                      borderRadius: 4,
                      background: "#f8f9fa",
                      marginBottom: 4,
                      cursor: "pointer",
                    }}
                    onClick={() => {
                      fetchNodeDetail(n.slug, lang).then(setDetail).catch(() => {});
                      cyRef.current?.nodes().unselect();
                      cyRef.current?.nodes(n.slug).select();
                    }}
                  >
                    <span style={{ fontWeight: 600 }}>{n.name}</span>{" "}
                    <span style={{ color: "#888" }}>
                      ({n.type} · {n.rel} · {t(n.direction === "out" ? "out" : "incoming")})
                    </span>
                  </li>
                ))}
              </ul>
            )}

            {detail.source_url && (
              <div style={{ marginTop: 12, fontSize: 12, wordBreak: "break-all" }}>
                <span style={{ fontWeight: 600 }}>{t("source")}</span>{" "}
                <a href={detail.source_url} target="_blank" rel="noreferrer">
                  {detail.source_url}
                </a>
              </div>
            )}
          </div>
        )}
      </aside>
    </div>
  );
}
