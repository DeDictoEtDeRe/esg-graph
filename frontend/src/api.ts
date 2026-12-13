// API client for the Django backend.
export interface GraphNode {
  slug: string;
  name: string;
  type: string;
  pillar: string | null;
}

// The backend returns each edge as a 3-tuple [source, target, relType].
export type GraphEdge = [string, string, string];

export interface Neighbour {
  slug: string;
  name: string;
  type: string;
  rel: string;
  direction: "out" | "in";
}

export interface ObligationContext {
  jurisdiction: string;
  org_type: string;
  industry: string;
  reporting_period: string;
  classification: string;
  deadline: string | null;
  assurance_required: boolean;
}

export interface NodeDetail {
  slug: string;
  name: string;
  type: string;
  pillar: string | null;
  payload: Record<string, unknown>;
  source_url: string | null;
  neighbours: Neighbour[];
  contexts: ObligationContext[];
}

async function getJSON<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`HTTP ${res.status} for ${url}`);
  }
  return res.json() as Promise<T>;
}

export function fetchGraph(lang: string): Promise<{ nodes: GraphNode[]; edges: GraphEdge[] }> {
  return getJSON(`/api/graph/?lang=${lang}`);
}

export function fetchNodeDetail(slug: string, lang: string): Promise<NodeDetail> {
  return getJSON(`/api/graph/node/${slug}/?lang=${lang}`);
}

export function searchNodes(q: string, lang: string): Promise<GraphNode[]> {
  return getJSON(`/api/graph/search/?q=${encodeURIComponent(q)}&lang=${lang}`);
}

export function filterNodes(params: { type?: string; pillar?: string }, lang: string): Promise<GraphNode[]> {
  const sp = new URLSearchParams();
  if (params.type) sp.set("type", params.type);
  if (params.pillar) sp.set("pillar", params.pillar);
  const qs = sp.toString();
  return getJSON(`/api/graph/filter/${qs ? "?" + qs : ""}&lang=${lang}`);
}
