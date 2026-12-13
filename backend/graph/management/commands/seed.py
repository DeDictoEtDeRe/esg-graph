"""Seed command: populate the knowledge graph with a bilingual sample dataset.

Run: .venv/Scripts/python manage.py seed
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from graph.models import (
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
    DisclosureFormat,
)


class Command(BaseCommand):
    help = "Seed the ESG knowledge graph with a bilingual sample dataset."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        # Clear existing data to make seed idempotent
        for Model in [
            ObligationContext, Relationship, EmissionFactor, Evidence,
            Recommendation, Requirement, EmissionCategory, GHGScope,
            DisclosureFormat, Standard, Framework, Organization, Jurisdiction,
        ]:
            Model.objects.all().delete()

        # --- Jurisdictions ---
        jurisdictions = [
            {"slug": "jur-eu", "name": "European Union", "name_zh": "歐盟", "code": "EU"},
            {"slug": "jur-us", "name": "United States", "name_zh": "美利堅合眾國", "code": "US"},
            {"slug": "jur-uk", "name": "United Kingdom", "name_zh": "英國", "code": "UK"},
            {"slug": "jur-cn", "name": "China", "name_zh": "中國", "code": "CN"},
        ]
        for j in jurisdictions:
            Jurisdiction.objects.create(slug=j["slug"], name=j["name"], name_zh=j["name_zh"],
                                        node_type="Jurisdiction", pillar="", payload={}, source_url=None,
                                        code=j["code"])

        # --- Organizations ---
        orgs = [
            {"slug": "org-sample", "name": "Sample Corp", "name_zh": "樣板公司",
             "org_type": "listed", "industry": "manufacturing", "size": "large"},
        ]
        for o in orgs:
            Organization.objects.create(slug=o["slug"], name=o["name"], name_zh=o["name_zh"],
                                        node_type="Organization", pillar="", payload={}, source_url=None,
                                        org_type=o["org_type"], industry=o["industry"], size=o["size"])

        # --- Frameworks ---
        frameworks = [
            {"slug": "fw-gri", "name": "Global Reporting Initiative", "name_zh": "全球報告倡議聯盟",
             "abbreviation": "GRI", "issuing_body": "GRI"},
            {"slug": "fw-ghgp", "name": "GHG Protocol", "name_zh": "溫室氣體核算原則",
             "abbreviation": "GHG Protocol", "issuing_body": "WRI / WBCSD"},
            {"slug": "fw-tcfid", "name": "TCFD", "name_zh": "氣候相關財務揭露任務工作組",
             "abbreviation": "TCFD", "issuing_body": "FSB"},
            {"slug": "fw-issb", "name": "ISSB", "name_zh": "國際可持續準則理事會",
             "abbreviation": "ISSB", "issuing_body": "IASB"},
            {"slug": "fw-csrd", "name": "CSRD", "name_zh": "歐盟可持續發展報告指令",
             "abbreviation": "CSRD", "issuing_body": "European Union"},
        ]
        for f in frameworks:
            Framework.objects.create(slug=f["slug"], name=f["name"], name_zh=f["name_zh"],
                                     node_type="Framework", pillar="", payload={}, source_url=None,
                                     abbreviation=f["abbreviation"], issuing_body=f["issuing_body"], version="")

        # --- Standards (ISO catalogue) ---
        standards = [
            {"slug": "std-iso-14001", "name": "ISO 14001", "name_zh": "ISO 14001",
             "iso_number": "14001", "abbreviation": "ISO 14001", "pillar": "Environmental",
             "status": "Active", "issuing_body": "ISO/TC 207"},
            {"slug": "std-iso-14064-1", "name": "ISO 14064-1", "name_zh": "ISO 14064-1",
             "iso_number": "14064-1", "abbreviation": "ISO 14064-1", "pillar": "Environmental",
             "status": "Active", "issuing_body": "ISO/TC 207"},
            {"slug": "std-iso-14067", "name": "ISO 14067", "name_zh": "ISO 14067",
             "iso_number": "14067", "abbreviation": "ISO 14067", "pillar": "Environmental",
             "status": "Active", "issuing_body": "ISO/TC 207"},
            {"slug": "std-iso-50001", "name": "ISO 50001", "name_zh": "ISO 50001",
             "iso_number": "50001", "abbreviation": "ISO 50001", "pillar": "Environmental",
             "status": "Active", "issuing_body": "ISO/PC 242"},
            {"slug": "std-iso-45001", "name": "ISO 45001", "name_zh": "ISO 45001",
             "iso_number": "45001", "abbreviation": "ISO 45001", "pillar": "Social",
             "status": "Active", "issuing_body": "ISO/PC 283"},
            {"slug": "std-iso-37001", "name": "ISO 37001", "name_zh": "ISO 37001",
             "iso_number": "37001", "abbreviation": "ISO 37001", "pillar": "Governance",
             "status": "Active", "issuing_body": "ISO/TC 309"},
        ]
        for s in standards:
            Standard.objects.create(slug=s["slug"], name=s["name"], name_zh=s["name_zh"],
                                   node_type="Standard", pillar=s.get("pillar", ""), payload={},
                                   source_url=None, iso_number=s["iso_number"],
                                   abbreviation=s["abbreviation"], issuing_body=s["issuing_body"],
                                   version="", status=s["status"], publication_date=None)

        # --- GHG Scopes ---
        scopes = [
            {"slug": "scope-1", "name": "Scope 1", "name_zh": "第一範圍", "scope_index": 1},
            {"slug": "scope-2", "name": "Scope 2", "name_zh": "第二範圍", "scope_index": 2},
            {"slug": "scope-3", "name": "Scope 3", "name_zh": "第三範圍", "scope_index": 3},
        ]
        for sc in scopes:
            GHGScope.objects.create(slug=sc["slug"], name=sc["name"], name_zh=sc["name_zh"],
                                   node_type="GHGScope", pillar="Environmental", payload={},
                                   source_url=None, scope_index=sc["scope_index"])

        # --- Five practical emission categories ---
        cats = [
            {"slug": "cat-stationary", "name": "Stationary Combustion", "name_zh": "固定設備燃燒",
             "category_index": 1, "typical_scope": "Scope 1"},
            {"slug": "cat-mobile", "name": "Mobile Combustion", "name_zh": "行動設備燃燒",
             "category_index": 2, "typical_scope": "Scope 1"},
            {"slug": "cat-process", "name": "Process & Fugitive", "name_zh": "製程與逸散",
             "category_index": 3, "typical_scope": "Scope 1"},
            {"slug": "cat-purchased-energy", "name": "Purchased Energy", "name_zh": "外購能源",
             "category_index": 4, "typical_scope": "Scope 2"},
            {"slug": "cat-value-chain", "name": "Value Chain", "name_zh": "價值鏈",
             "category_index": 5, "typical_scope": "Scope 3"},
        ]
        for c in cats:
            EmissionCategory.objects.create(slug=c["slug"], name=c["name"], name_zh=c["name_zh"],
                                           node_type="EmissionCategory", pillar="Environmental",
                                           payload={}, source_url=None,
                                           category_index=c["category_index"], typical_scope=c["typical_scope"])

        # --- Requirements ---
        reqs = [
            {"slug": "req-csrd-report", "name": "CSRD Annual Sustainability Report", "name_zh": "CSRD 年度可持續發展報告",
             "regulation_ref": "Directive 2022/2464", "pillar": "Cross-cutting"},
            {"slug": "req-ghg-inventory", "name": "Annual GHG Inventory", "name_zh": "年度溫室氣體盤查",
             "regulation_ref": "GHG Protocol", "pillar": "Environmental"},
            {"slug": "req-climate-disclosure", "name": "Climate-related Financial Disclosure", "name_zh": "氣候相關財務揭露",
             "regulation_ref": "TCFD / IFRS S2", "pillar": "Environmental"},
            {"slug": "req-anti-bribery", "name": "Anti-Bribery Management System", "name_zh": "反賄賂管理系統",
             "regulation_ref": "ISO 37001", "pillar": "Governance"},
        ]
        for r in reqs:
            Requirement.objects.create(slug=r["slug"], name=r["name"], name_zh=r["name_zh"],
                                       node_type="Requirement", pillar=r.get("pillar", ""),
                                       payload={}, source_url=None,
                                       regulation_ref=r["regulation_ref"],
                                       compliance_deadline=None, assurance_required=False)

        # --- Recommendations ---
        recs = [
            {"slug": "rec-carbon-neutral", "name": "Carbon Neutral Claims", "name_zh": "碳中和聲明",
             "originating_framework": "ISO 14068-1", "pillar": "Environmental"},
        ]
        for rc in recs:
            Recommendation.objects.create(slug=rc["slug"], name=rc["name"], name_zh=rc["name_zh"],
                                         node_type="Recommendation", pillar=rc.get("pillar", ""),
                                         payload={}, source_url=None,
                                         originating_framework=rc["originating_framework"])

        # --- Evidence ---
        evs = [
            {"slug": "ev-gri-data-table", "name": "GRI Data Tables", "name_zh": "GRI 資料表",
             "evidence_type": "data_table", "document_ref": "GRI 102-55"},
        ]
        for ev in evs:
            Evidence.objects.create(slug=ev["slug"], name=ev["name"], name_zh=ev["name_zh"],
                                   node_type="Evidence", pillar="", payload={}, source_url=None,
                                   evidence_type=ev["evidence_type"], document_ref=ev["document_ref"])

        # --- Emission Factors ---
        efs = [
            {"slug": "ef-diesel-mobile", "name": "Diesel EF (Mobile)", "name_zh": "柴油排放係數（行動）",
             "gas": "CO2", "unit": "kg CO2/L", "value": 2.64, "source": "EPA",
             "geographic_applicability": "Global", "reference_year": 2023,
             "methodology": "Fuel combustion"},
            {"slug": "ef-electricity-eu", "name": "EU Grid EF (Purchased Electricity)", "name_zh": "歐盟電網排放係數",
             "gas": "CO2", "unit": "kg CO2/kWh", "value": 0.28, "source": "DEFRA",
             "geographic_applicability": "EU", "reference_year": 2023,
             "methodology": "Market-based"},
        ]
        for ef in efs:
            EmissionFactor.objects.create(slug=ef["slug"], name=ef["name"], name_zh=ef["name_zh"],
                                         node_type="EmissionFactor", pillar="Environmental",
                                         payload={}, source_url=None,
                                         gas=ef["gas"], unit=ef["unit"], value=ef["value"],
                                         source=ef["source"], geographic_applicability=ef["geographic_applicability"],
                                         reference_year=ef["reference_year"], methodology=ef["methodology"])

        # --- Disclosure Formats ---
        dformats = [
            {"slug": "fmt-ecef", "name": "ESEF", "name_zh": "ESEF", "mime_family": "HTML+XBRL",
             "governing_body": "ESMA"},
            {"slug": "fmt-xbrl", "name": "XBRL", "name_zh": "XBRL", "mime_family": "XML",
             "governing_body": "XBRL US"},
            {"slug": "fmt-jsonld", "name": "JSON-LD", "name_zh": "JSON-LD", "mime_family": "JSON",
             "governing_body": "W3C"},
            {"slug": "fmt-pdf", "name": "PDF Report", "name_zh": "PDF 報告", "mime_family": "PDF",
             "governing_body": "Voluntary"},
        ]
        for d in dformats:
            DisclosureFormat.objects.create(slug=d["slug"], name=d["name"], name_zh=d["name_zh"],
                                           node_type="DisclosureFormat", pillar="",
                                           payload={}, source_url=None,
                                           mime_family=d["mime_family"], governing_body=d["governing_body"])

        # --- Relationships (typed edges) ---
        edges = [
            # Category -> Scope
            ("cat-stationary", "scope-1", "SCOPE_OF"),
            ("cat-mobile", "scope-1", "SCOPE_OF"),
            ("cat-process", "scope-1", "SCOPE_OF"),
            ("cat-purchased-energy", "scope-2", "SCOPE_OF"),
            ("cat-value-chain", "scope-3", "SCOPE_OF"),
            # Scope belongs to Environmental
            ("scope-1", "jur-eu", "VALID_IN"),
            # Requirements -> Frameworks
            ("req-csrd-report", "fw-csrd", "REPORTED_UNDER"),
            ("req-csrd-report", "jur-eu", "VALID_IN"),
            ("req-ghg-inventory", "fw-ghgp", "REPORTED_UNDER"),
            ("req-ghg-inventory", "fw-gri", "RECOMMENDED_BY"),
            ("req-climate-disclosure", "fw-tcfid", "REPORTED_UNDER"),
            ("req-climate-disclosure", "fw-issb", "REPORTED_UNDER"),
            ("req-anti-bribery", "std-iso-37001", "IMPLEMENTS"),
            # Emission factors measured by scope
            ("ef-diesel-mobile", "scope-1", "MEASURED_BY"),
            ("ef-electricity-eu", "scope-2", "MEASURED_BY"),
            # Disclosure format
            ("req-csrd-report", "fmt-ecef", "FILED_IN_FORMAT"),
            # Evidence
            ("req-csrd-report", "ev-gri-data-table", "ASSURED_BY"),
            # Carbon neutral recommendation
            ("rec-carbon-neutral", "std-iso-14067", "RECOMMENDED_BY"),
        ]
        for src, tgt, rel in edges:
            Relationship.objects.create(source_slug=src, target_slug=tgt, rel_type=rel)

        # --- Obligation Contexts ---
        ocs = [
            {"requirement_slug": "req-csrd-report", "jurisdiction_slug": "jur-eu",
             "org_type": "listed", "industry": "manufacturing", "reporting_period": "2025",
             "classification": "MANDATORY"},
            {"requirement_slug": "req-csrd-report", "jurisdiction_slug": "jur-us",
             "org_type": "listed", "industry": "manufacturing", "reporting_period": "2025",
             "classification": "NOT_APPLICABLE"},
            {"requirement_slug": "req-ghg-inventory", "jurisdiction_slug": "jur-eu",
             "org_type": "listed", "industry": "manufacturing", "reporting_period": "2025",
             "classification": "RECOMMENDED"},
            {"requirement_slug": "req-climate-disclosure", "jurisdiction_slug": "jur-us",
             "org_type": "listed", "industry": "manufacturing", "reporting_period": "2025",
             "classification": "MANDATORY"},
            {"requirement_slug": "req-anti-bribery", "jurisdiction_slug": "jur-uk",
             "org_type": "listed", "industry": "", "reporting_period": "2025",
             "classification": "RECOMMENDED"},
        ]
        for oc in ocs:
            ObligationContext.objects.create(**oc)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded: {Jurisdiction.objects.count()} jurisdictions, "
            f"{Standard.objects.count()} standards, "
            f"{EmissionCategory.objects.count()} emission categories, "
            f"{Relationship.objects.count()} relationships, "
            f"{ObligationContext.objects.count()} obligation contexts."
        ))
