"""DRF API for the ESG adaptive graph knowledge backend."""
from django.db.models import Q
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    EmissionCategory,
    EmissionFactor,
    Evidence,
    Framework,
    GHGScope,
    Jurisdiction,
    ObligationContext,
    Organization,
    Recommendation,
    Relationship,
    Requirement,
    Standard,
)


class Node:
    @staticmethod
    def _node(m, lang):
        if lang in ("zh-TW", "zh-hant"):
            name = m.name_zh or m.name
        else:
            name = m.name
        return {"slug": m.slug, "name": name, "type": m.node_type, "pillar": m.pillar}


def _all_nodes(lang):
    """Return all nodes from all model tables as a flat list."""
    result = []
    for model, type_label in [
        (Jurisdiction, "Jurisdiction"),
        (Organization, "Organization"),
        (Framework, "Framework"),
        (Standard, "Standard"),
        (EmissionCategory, "EmissionCategory"),
        (GHGScope, "GHGScope"),
        (Requirement, "Requirement"),
        (Recommendation, "Recommendation"),
        (Evidence, "Evidence"),
        (EmissionFactor, "EmissionFactor"),
    ]:
        for obj in model.objects.all():
            name = obj.name_zh if (lang in ("zh-TW", "zh-hant") and obj.name_zh) else obj.name
            pillar = getattr(obj, "pillar", None) or None
            result.append({"slug": obj.slug, "name": name, "type": type_label, "pillar": pillar})
    return result


def _get_node(slug, lang):
    for model, type_label in [
        (Jurisdiction, "Jurisdiction"),
        (Organization, "Organization"),
        (Framework, "Framework"),
        (Standard, "Standard"),
        (EmissionCategory, "EmissionCategory"),
        (GHGScope, "GHGScope"),
        (Requirement, "Requirement"),
        (Recommendation, "Recommendation"),
        (Evidence, "Evidence"),
        (EmissionFactor, "EmissionFactor"),
    ]:
        try:
            obj = model.objects.get(slug=slug)
        except model.DoesNotExist:
            continue
        name = obj.name_zh if (lang in ("zh-TW", "zh-hant") and obj.name_zh) else obj.name
        return {
            "slug": slug,
            "name": name,
            "type": type_label,
            "pillar": getattr(obj, "pillar", None) or None,
            "payload": obj.payload,
            "source_url": obj.source_url,
        }
    return None


class GraphView(APIView):
    """GET /api/graph/ — returns the full node list and edge list."""

    def get(self, request):
        lang = request.query_params.get("lang", "en")
        nodes = _all_nodes(lang)
        edges = list(
            Relationship.objects.values_list("source_slug", "target_slug", "rel_type")
        )
        return Response({"nodes": nodes, "edges": edges, "lang": lang})


class NodeDetailView(APIView):
    """GET /api/graph/node/{slug}/ — returns a single node with its neighbourhood."""

    def get(self, request, slug):
        lang = request.query_params.get("lang", "en")
        node = _get_node(slug, lang)
        if node is None:
            return Response({"error": "not found", "slug": slug}, status=404)

        # Find all relationships where this slug is source or target
        rels = Relationship.objects.filter(
            Q(source_slug=slug) | Q(target_slug=slug)
        ).values("source_slug", "target_slug", "rel_type", "valid_from", "valid_to")

        neighbours = []
        for r in rels:
            if r["source_slug"] == slug:
                other = r["target_slug"]
                direction = "out"
            else:
                other = r["source_slug"]
                direction = "in"
            n = _get_node(other, lang)
            if n:
                neighbours.append({
                    "slug": n["slug"],
                    "name": n["name"],
                    "type": n["type"],
                    "rel": r["rel_type"],
                    "direction": direction,
                })

        # Obligation contexts for requirements
        contexts = []
        if node.get("type") == "Requirement":
            for oc in ObligationContext.objects.filter(requirement_slug=slug):
                contexts.append({
                    "jurisdiction": oc.jurisdiction_slug,
                    "org_type": oc.org_type,
                    "industry": oc.industry,
                    "reporting_period": oc.reporting_period,
                    "classification": oc.classification,
                    "deadline": oc.deadline.isoformat() if oc.deadline else None,
                    "assurance_required": oc.assurance_required,
                })

        return Response({**node, "neighbours": neighbours, "contexts": contexts})


class SearchView(APIView):
    """GET /api/graph/search/?q=...&lang=en — search node names."""

    def get(self, request):
        lang = request.query_params.get("lang", "en")
        q = request.query_params.get("q", "").strip().lower()
        if not q:
            return Response([])
        all_nodes = _all_nodes(lang)
        results = [n for n in all_nodes if q in n["name"].lower() or q in n["slug"]]
        return Response(results[:50])


class FilterView(APIView):
    """GET /api/graph/filter/?type=...&pillar=...&lang=en — filtered node list."""

    def get(self, request):
        lang = request.query_params.get("lang", "en")
        all_nodes = _all_nodes(lang)
        node_type = request.query_params.get("type", "").strip()
        pillar = request.query_params.get("pillar", "").strip()
        if node_type:
            all_nodes = [n for n in all_nodes if n["type"] == node_type]
        if pillar:
            all_nodes = [n for n in all_nodes if n.get("pillar") == pillar]
        return Response(all_nodes)
