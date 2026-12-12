"""``clinical-protocol`` command line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from . import __version__
from .designs import DESIGN_KEYS, DESIGNS
from .protocol import build_plan
from .queries import build_queries, term_from_slug
from .render import (
    render,
    render_designs_json,
    render_designs_markdown,
    render_designs_tex,
    render_query_markdown,
    render_query_tex,
)

EXIT_OK = 0
EXIT_RUNTIME = 1
EXIT_USAGE = 2


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--lang", choices=("zh", "en"), default="zh", help="output language (default: zh)")
    parser.add_argument("--format", choices=("md", "json", "tex"), default="md", help="output format (default: md)")
    parser.add_argument("--out", type=Path, help="write output to this file instead of stdout")


def _write(text: str, out: Path | None) -> None:
    if out is None:
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="clinical-protocol",
        description=(
            "Generate a complete clinical study protocol blueprint for eight designs, "
            "with reporting-checklist maps, sample-size estimates and copy-ready PubMed queries."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="generate a full protocol blueprint")
    gen.add_argument("--design", required=True, choices=DESIGN_KEYS)
    gen.add_argument("--topic", required=True, help="study topic or working title")
    gen.add_argument("--population", default="", help="target population")
    gen.add_argument("--intervention", default="", help="intervention or exposure")
    gen.add_argument("--comparator", default="", help="comparator or control")
    gen.add_argument("--outcome", default="", help="primary outcome")
    gen.add_argument("--mesh-slug", help="MeSH descriptor slug, e.g. d001281-atrial-fibrillation")
    gen.add_argument("--alpha", type=float, default=0.05, help="two-sided alpha (default: 0.05)")
    gen.add_argument("--power", type=float, default=0.8, help="target power (default: 0.8)")
    gen.add_argument("--dropout", type=float, default=0.0, help="anticipated dropout proportion (default: 0)")
    _add_common(gen)

    designs = sub.add_parser("designs", help="list the eight designs and their standards")
    _add_common(designs)

    query = sub.add_parser("pubmed-query", help="build a copy-ready PubMed / Europe PMC query")
    query.add_argument("--design", required=True, choices=DESIGN_KEYS)
    query.add_argument("--term", help="MeSH term, e.g. \"Atrial Fibrillation\"")
    query.add_argument("--mesh-slug", help="derive the MeSH term from a descriptor slug instead of --term")
    _add_common(query)
    return parser


def _cmd_generate(args: argparse.Namespace) -> int:
    plan = build_plan(
        args.design,
        args.topic,
        args.population,
        args.intervention,
        args.comparator,
        args.outcome,
        lang=args.lang,
        mesh_slug=args.mesh_slug,
        alpha=args.alpha,
        power=args.power,
        dropout=args.dropout,
    )
    _write(render(plan, args.format), args.out)
    return EXIT_OK


def _cmd_designs(args: argparse.Namespace) -> int:
    if args.format == "json":
        text = render_designs_json()
    elif args.format == "tex":
        text = render_designs_tex(args.lang)
    else:
        text = render_designs_markdown(args.lang)
    _write(text, args.out)
    return EXIT_OK


def _cmd_query(args: argparse.Namespace) -> int:
    if not args.term and not args.mesh_slug:
        raise ValueError("pubmed-query needs --term or --mesh-slug")
    term = args.term or term_from_slug(args.mesh_slug)
    queries = build_queries(args.design, term, slug=args.mesh_slug, lang=args.lang)
    if args.format == "json":
        text = json.dumps(queries.as_dict(), ensure_ascii=False, indent=2) + "\n"
    elif args.format == "tex":
        text = render_query_tex(queries, args.lang)
    else:
        text = render_query_markdown(queries, args.lang)
    _write(text, args.out)
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "generate": _cmd_generate,
        "designs": _cmd_designs,
        "pubmed-query": _cmd_query,
    }
    try:
        return handlers[args.command](args)
    except (ValueError, KeyError) as exc:
        message = exc.args[0] if exc.args else str(exc)
        sys.stderr.write(f"error: {message}\n")
        return EXIT_USAGE
    except OSError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return EXIT_RUNTIME


def entrypoint() -> None:  # pragma: no cover - thin wrapper for console script
    raise SystemExit(main())


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
