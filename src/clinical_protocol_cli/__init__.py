"""Clinical study protocol generator with reporting checklists and PubMed queries."""

from __future__ import annotations

__version__ = "1.1.0"

from .designs import (  # noqa: E402
    CHECKLIST_SITE,
    DEFAULT_SITE,
    DESIGN_KEYS,
    DESIGNS,
    DESIGN_QUERIES,
    EUROPEPMC_QUERIES,
    Design,
    ReportingStandard,
    get_design,
    get_standard,
    standards_for,
)
from .protocol import BOUNDARY_EN, BOUNDARY_ZH, ProtocolPlan, build_plan  # noqa: E402
from .queries import QuerySet, build_queries, design_site_url, term_from_slug, validate_slug  # noqa: E402
from .render import (  # noqa: E402
    render,
    render_designs_json,
    render_designs_markdown,
    render_designs_tex,
    render_json,
    render_markdown,
    render_query_markdown,
    render_query_tex,
    render_tex,
)
from .sample_size import (  # noqa: E402
    SampleSizeResult,
    case_report,
    diagnostic_accuracy,
    estimate,
    pooled_precision,
    prediction_epv,
    single_proportion,
    survival_events,
    two_means,
    two_proportions,
)

__all__ = [
    "__version__",
    "DESIGNS",
    "DESIGN_KEYS",
    "DESIGN_QUERIES",
    "EUROPEPMC_QUERIES",
    "Design",
    "ReportingStandard",
    "get_design",
    "get_standard",
    "standards_for",
    "DEFAULT_SITE",
    "CHECKLIST_SITE",
    "ProtocolPlan",
    "build_plan",
    "BOUNDARY_ZH",
    "BOUNDARY_EN",
    "QuerySet",
    "build_queries",
    "design_site_url",
    "term_from_slug",
    "validate_slug",
    "render",
    "render_markdown",
    "render_json",
    "render_tex",
    "render_designs_markdown",
    "render_designs_json",
    "render_designs_tex",
    "render_query_markdown",
    "render_query_tex",
    "SampleSizeResult",
    "estimate",
    "two_proportions",
    "two_means",
    "single_proportion",
    "diagnostic_accuracy",
    "survival_events",
    "prediction_epv",
    "pooled_precision",
    "case_report",
]
