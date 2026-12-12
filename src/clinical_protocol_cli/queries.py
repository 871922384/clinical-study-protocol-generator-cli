"""Build copy-ready PubMed and Europe PMC queries plus canonical site links."""

from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass

from .designs import DEFAULT_SITE, Design, get_design

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,119}$")
_DESCRIPTOR_RE = re.compile(r"^[a-z]\d{6}-")


def validate_slug(slug: str) -> str:
    value = slug.strip().strip("/")
    if not value or not _SLUG_RE.match(value) or value.endswith("-"):
        raise ValueError("slug must be a lowercase MeSH descriptor slug such as d001281-atrial-fibrillation")
    return value


def term_from_slug(slug: str) -> str:
    """Best-effort descriptor text from a slug such as ``d003920-diabetes-mellitus``."""
    value = validate_slug(slug)
    value = _DESCRIPTOR_RE.sub("", value)
    return " ".join(part for part in value.split("-") if part).title()


def _quote(term: str) -> str:
    cleaned = " ".join(term.split())
    if not cleaned:
        raise ValueError("term must be a non-empty MeSH term")
    return cleaned.replace('"', "")


@dataclass(frozen=True)
class QuerySet:
    term: str
    design: Design
    pubmed_query: str
    pubmed_url: str
    europepmc_query: str
    europepmc_url: str
    site_url: str | None

    def as_dict(self) -> dict[str, object]:
        return {
            "term": self.term,
            "design": self.design.key,
            "pubmed_query": self.pubmed_query,
            "pubmed_url": self.pubmed_url,
            "europepmc_query": self.europepmc_query,
            "europepmc_url": self.europepmc_url,
            "site_url": self.site_url,
        }


def design_site_url(design: str, slug: str, lang: str = "en", base_url: str = DEFAULT_SITE) -> str:
    """Canonical MeSH x design page for one design and slug."""
    get_design(design)
    slug_value = validate_slug(slug)
    prefix = "" if lang == "zh" else f"/{lang}"
    return f"{base_url.rstrip('/')}{prefix}/mesh/{slug_value}/design/{design}/"


def build_queries(
    design: str,
    term: str,
    *,
    slug: str | None = None,
    lang: str = "en",
    base_url: str = DEFAULT_SITE,
) -> QuerySet:
    """Build the PubMed and Europe PMC queries for one design and MeSH term."""
    catalogue = get_design(design)
    mesh_term = _quote(term)
    pubmed_query = f'("{mesh_term}"[MeSH Terms]) AND ({catalogue.pubmed})'
    europepmc_query = f'MESH:"{mesh_term}" AND ({catalogue.europepmc})'
    site_url = design_site_url(design, slug, lang, base_url) if slug else None
    return QuerySet(
        term=mesh_term,
        design=catalogue,
        pubmed_query=pubmed_query,
        pubmed_url="https://pubmed.ncbi.nlm.nih.gov/?term=" + urllib.parse.quote(pubmed_query, safe=""),
        europepmc_query=europepmc_query,
        europepmc_url="https://europepmc.org/search?query=" + urllib.parse.quote(europepmc_query, safe=""),
        site_url=site_url,
    )
