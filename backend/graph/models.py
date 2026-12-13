"""Core knowledge-graph models for the ESG adaptive graph backend.

Implements the Specification's entity list plus the two auxiliary entities
(`Obligation_Context` and `Graph_Version`), and the single `Relationship` table
pattern from TechnicalDetail.md.
"""
from django.db import models


class Node(models.Model):
    """Base node with a JSONB-like payload for standard-specific fields.

    Uses a JSONField for the payload to keep schema flexible while allowing
    arbitrary ISO/version/framework metadata without migrations.
    """

    # Common fields
    slug = models.SlugField(max_length=120, unique=True)
    name = models.CharField(max_length=200, db_index=True)  # English name
    name_zh = models.CharField(max_length=200, blank=True)  # Traditional Chinese name
    node_type = models.CharField(max_length=40)  # e.g. "ESG_Term", "ISO_Standard"
    pillar = models.CharField(max_length=40, blank=True, null=True, default=None)  # Environmental / Social / Governance / Cross-cutting
    payload = models.JSONField(default=dict, blank=True)
    source_url = models.URLField(max_length=500, blank=True, null=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class Jurisdiction(Node):
    """Country or regulatory territory (e.g., EU, US, UK, CN)."""

    code = models.CharField(max_length=10, db_index=True, default="")
    description_en = models.TextField(blank=True, default="")
    description_zh = models.TextField(blank=True, default="")


class Organization(Node):
    """Reporting entity."""

    org_type = models.CharField(max_length=80, blank=True, default="")  # listed, private, NGO, ...
    industry = models.CharField(max_length=80, blank=True, default="")
    size = models.CharField(max_length=40, blank=True, default="")


class Framework(Node):
    """Reporting framework: GRI, SASB, TCFD, ISSB, CSRD, GHG Protocol, etc."""

    abbreviation = models.CharField(max_length=20, db_index=True, default="")
    issuing_body = models.CharField(max_length=200, blank=True, default="")
    version = models.CharField(max_length=40, blank=True, default="")


class Standard(Node):
    """Technical or reporting standard (ISO 14001, ISO 14064-1, ISO 50001, etc.).

    ISO standards are first-class nodes as required by Specification Section 6.1.
    """

    abbreviation = models.CharField(max_length=40, db_index=True, default="")
    iso_number = models.CharField(max_length=40, blank=True, default="")
    issuing_body = models.CharField(max_length=200, blank=True, default="")
    version = models.CharField(max_length=40, blank=True, default="")
    status = models.CharField(
        max_length=40,
        default="Active",
        choices=[
            ("Active", "Active"),
            ("Under development", "Under development"),
            ("Withdrawn", "Withdrawn"),
            ("Superseded", "Superseded"),
        ],
    )
    publication_date = models.DateField(blank=True, null=True, default=None)


class EmissionCategory(Node):
    """One of the five practical operational emission categories."""

    category_index = models.PositiveSmallIntegerField(default=1)
    typical_scope = models.CharField(max_length=10, default="")


class GHGScope(Node):
    """Official GHG Protocol scopes 1, 2, 3."""

    scope_index = models.PositiveSmallIntegerField()


class Requirement(Node):
    """An obligation imposed by a rule or regulation."""

    regulation_ref = models.CharField(max_length=120, blank=True, default="")
    compliance_deadline = models.DateField(blank=True, null=True, default=None)
    assurance_required = models.BooleanField(default=False)


class Recommendation(Node):
    """A voluntary or recommended practice."""

    originating_framework = models.CharField(max_length=80, blank=True, default="")


class Evidence(Node):
    """Supporting document or measurement."""

    evidence_type = models.CharField(max_length=40, blank=True, default="")
    document_ref = models.CharField(max_length=200, blank=True, default="")


class EmissionFactor(Node):
    """Emission factor with documented unit, source, and applicability."""

    gas = models.CharField(max_length=20, blank=True, default="CO2")
    unit = models.CharField(max_length=40, blank=True, default="")
    value = models.FloatField(blank=True, null=True, default=None)
    geographic_applicability = models.CharField(max_length=80, blank=True, default="")
    reference_year = models.PositiveIntegerField(blank=True, null=True, default=None)
    source = models.CharField(max_length=200, blank=True, default="")
    methodology = models.CharField(max_length=200, blank=True, default="")


class DisclosureFormat(Node):
    """Data or document format used to file/tag/publish ESG disclosures."""

    mime_family = models.CharField(max_length=40, blank=True, default="")
    governing_body = models.CharField(max_length=200, blank=True, default="")


class Relationship(models.Model):
    """Typed edge between two node slugs.

    A single relationship table is the source of truth for all edges,
    matching the pattern in TechnicalDetail.md Section 2.
    """

    REL_TYPES = [
        "BELONGS_TO",
        "DEFINED_BY",
        "REQUIRED_BY",
        "RECOMMENDED_BY",
        "APPLIES_TO",
        "VALID_IN",
        "EFFECTIVE_FROM",
        "SUPERSEDES",
        "IMPLEMENTS",
        "MEASURED_BY",
        "REPORTED_UNDER",
        "CALCULATED_FROM",
        "ASSURED_BY",
        "FILED_IN_FORMAT",
        "TAGGED_WITH",
        "SCOPE_OF",
    ]

    source_slug = models.CharField(max_length=120, db_index=True)
    target_slug = models.CharField(max_length=120, db_index=True)
    rel_type = models.CharField(max_length=40, db_index=True, choices=[(t, t) for t in REL_TYPES])
    valid_from = models.DateField(blank=True, null=True, default=None)
    valid_to = models.DateField(blank=True, null=True, default=None)
    source_ref = models.CharField(max_length=300, blank=True, default="")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["source_slug", "target_slug", "rel_type"],
                name="unique_edge",
            )
        ]


class ObligationContext(models.Model):
    """Contextual classification of a Requirement in a specific context.

    A requirement is MANDATORY/RECOMMENDED/VOLUNTARY/NOT_APPLICABLE per
    (jurisdiction, org_type, reporting_period), never permanently attached to
    the term itself.
    """

    CLASSIFICATIONS = [
        ("MANDATORY", "MANDATORY"),
        ("RECOMMENDED", "RECOMMENDED"),
        ("VOLUNTARY", "VOLUNTARY"),
        ("NOT_APPLICABLE", "NOT_APPLICABLE"),
    ]

    requirement_slug = models.CharField(max_length=120, db_index=True)
    jurisdiction_slug = models.CharField(max_length=120, blank=True, default="")
    org_type = models.CharField(max_length=80, blank=True, default="")
    industry = models.CharField(max_length=80, blank=True, default="")
    reporting_period = models.CharField(max_length=40, blank=True, default="")
    classification = models.CharField(max_length=20, choices=CLASSIFICATIONS, default="RECOMMENDED")
    deadline = models.DateField(blank=True, null=True, default=None)
    assurance_required = models.BooleanField(default=False)
    source_url = models.URLField(max_length=500, blank=True, null=True, default=None)


class GraphVersion(models.Model):
    """Frozen snapshot of the knowledge graph for a specific report."""

    version = models.CharField(max_length=60, unique=True)
    label = models.CharField(max_length=200, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    data_cutoff = models.DateField(blank=True, null=True, default=None)
