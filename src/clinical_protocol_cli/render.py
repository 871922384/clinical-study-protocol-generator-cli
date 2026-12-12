"""Render a :class:`ProtocolPlan` as Markdown, JSON or LaTeX."""

from __future__ import annotations

import json

from .designs import CHECKLIST_SITE, DESIGN_KEYS
from .protocol import BOUNDARY_EN, BOUNDARY_ZH, ProtocolPlan
from .queries import QuerySet

_TEX_REPLACEMENTS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def tex_escape(text: str) -> str:
    return "".join(_TEX_REPLACEMENTS.get(char, char) for char in text)


def _pick(zh: str, en: str, lang: str) -> str:
    return zh if lang == "zh" else en


def render_markdown(plan: ProtocolPlan) -> str:
    lang = plan.lang
    lines: list[str] = []
    add = lines.append

    add(f"# {_pick(plan.title_zh, plan.title_en, lang)}")
    add("")
    add(f"> {_pick(BOUNDARY_ZH, BOUNDARY_EN, lang)}")
    add("")

    add(_pick("## 1. 方案概览", "## 1. Protocol snapshot", lang))
    add("")
    add(_pick("| 项目 | 内容 |", "| Item | Value |", lang))
    add("| --- | --- |")
    add(f"| {_pick('研究设计', 'Design', lang)} | {_pick(plan.design.name_zh, plan.design.name_en, lang)} (`{plan.design.key}`) |")
    add(f"| {_pick('设计家族', 'Family', lang)} | {_pick(plan.design.family_zh, plan.design.family_en, lang)} |")
    add(f"| {_pick('报告规范', 'Reporting standard', lang)} | {' / '.join(plan.design.standards)} |")
    add(f"| {_pick('估计目标', 'Estimand', lang)} | {_pick(plan.design.estimand_zh, plan.design.estimand_en, lang)} |")
    add(f"| {_pick('方案语言', 'Language', lang)} | {lang} |")
    add("")

    add(_pick("## 2. PICO / PECO 要素", "## 2. PICO / PECO elements", lang))
    add("")
    add(_pick("| 字母 | 要素 | 本方案定义 |", "| Letter | Element | Definition |", lang))
    add("| --- | --- | --- |")
    for letter, zh, en, value in plan.pico_values():
        add(f"| {letter} | {_pick(zh, en, lang)} | {value} |")
    add("")

    add(_pick("## 3. 纳排标准占位", "## 3. Eligibility placeholders", lang))
    add("")
    add(_pick("**纳入标准**（待方案会逐条确定）", "**Inclusion criteria** (to be finalised at the protocol meeting)", lang))
    add("")
    add(_pick("- 目标人群的诊断或风险定义", "- Diagnosis or risk definition for the target population", lang))
    add(_pick("- 年龄与知情同意要求", "- Age and informed-consent requirements", lang))
    add(_pick("- 可完成随访或数据链接的最低条件", "- Minimum conditions for complete follow-up or data linkage", lang))
    add("")
    add(_pick("**排除标准**", "**Exclusion criteria**", lang))
    add("")
    add(_pick("- 影响结局判定的合并症或既往治疗", "- Comorbidity or prior treatment that affects outcome assessment", lang))
    add(_pick("- 妊娠、哺乳或其它特殊人群保护条件", "- Pregnancy, lactation or other protected-population conditions", lang))
    add(_pick("- 数据缺失或随访不可及", "- Missing data or unreachable follow-up", lang))
    add("")

    add(_pick("## 4. 终点定义", "## 4. Endpoints", lang))
    add("")
    add(f"**{_pick('主要终点', 'Primary endpoint', lang)}**: {_pick(plan.design.primary_outcome_zh, plan.design.primary_outcome_en, lang)}")
    add("")
    add(f"- {_pick('本方案填写', 'Specified here', lang)}: {plan.outcome}")
    add("")
    add(f"**{_pick('次要终点', 'Secondary endpoints', lang)}**")
    add("")
    for item in (plan.design.secondary_outcomes_zh if lang == "zh" else plan.design.secondary_outcomes_en):
        add(f"- {item}")
    add("")

    add(_pick("## 5. 报告规范逐章核对清单", "## 5. Reporting checklist by section", lang))
    add("")
    for std in plan.standards:
        name = std.name_zh if lang == "zh" else std.name_en
        add(f"### {std.key} — {name} ({std.items} {_pick('条', 'items', lang)})")
        add("")
        add(_pick("| 章节 | 需覆盖内容 | 状态 |", "| Section | What to cover | Status |", lang))
        add("| --- | --- | --- |")
        for sid, zh, en in std.sections:
            add(f"| `{sid}` | {_pick(zh, en, lang)} | [ ] |")
        add("")
    add(f"{_pick('完整核对单', 'Full checklists', lang)}: {CHECKLIST_SITE}")
    add("")

    add(_pick("## 6. 统计分析计划", "## 6. Statistical analysis plan", lang))
    add("")
    add(f"**{_pick('主分析', 'Primary analysis', lang)}**")
    add("")
    for item in (plan.design.primary_analysis_zh if lang == "zh" else plan.design.primary_analysis_en):
        add(f"- {item}")
    add("")
    add(f"**{_pick('敏感性分析', 'Sensitivity analyses', lang)}**")
    add("")
    for item in (plan.design.sensitivity_zh if lang == "zh" else plan.design.sensitivity_en):
        add(f"- {item}")
    add("")

    add(_pick("## 7. 样本量估算示例", "## 7. Sample-size estimation example", lang))
    add("")
    add(f"- {_pick('方法', 'Method', lang)}: `{plan.sample_size.method}` — {_pick(plan.sample_size.label_zh, plan.sample_size.label_en, lang)}")
    add(f"- {_pick('结果', 'Result', lang)}: {plan.sample_size.value}")
    add(f"- {_pick('参数', 'Parameters', lang)}: {_pick(plan.sample_size.detail_zh, plan.sample_size.detail_en, lang)}")
    add("")
    add(_pick(
        "> 解析估算仅用于方案骨架，正式样本量须由统计师按主要终点与设计效应复核。",
        "> This analytic estimate is a scaffold only; a statistician must confirm the final sample size against the primary endpoint and design effect.",
        lang,
    ))
    add("")

    add(_pick("## 8. PubMed / Europe PMC 检索式", "## 8. PubMed / Europe PMC queries", lang))
    add("")
    add(_pick("**PubMed（可直接复制）**", "**PubMed (copy-ready)**", lang))
    add("")
    add("```text")
    add(plan.queries.pubmed_query)
    add("```")
    add("")
    add(f"- {_pick('在线执行', 'Run online', lang)}: {plan.queries.pubmed_url}")
    add("")
    add(_pick("**Europe PMC（可直接复制）**", "**Europe PMC (copy-ready)**", lang))
    add("")
    add("```text")
    add(plan.queries.europepmc_query)
    add("```")
    add("")
    add(f"- {_pick('在线执行', 'Run online', lang)}: {plan.queries.europepmc_url}")
    add("")

    add(_pick("## 9. 投稿时间线里程碑", "## 9. Submission timeline", lang))
    add("")
    add(_pick("| 时间 | 里程碑 |", "| Period | Milestone |", lang))
    add("| --- | --- |")
    for period, zh, en in plan.timeline:
        add(f"| {period} | {_pick(zh, en, lang)} |")
    add("")

    add(_pick("## 10. 站点直链", "## 10. Canonical links", lang))
    add("")
    add(f"- {_pick('报告核对单', 'Reporting checklists', lang)}: {CHECKLIST_SITE}")
    for label, url in plan.site_links().items():
        if label == "checklists" or not url:
            continue
        add(f"- {_pick('MeSH × 设计页', 'MeSH x design page', lang)}: {url}")
    add("")
    add("---")
    add("")
    add(f"{_pick(BOUNDARY_ZH, BOUNDARY_EN, lang)}")
    add("")
    return "\n".join(lines)


def render_json(plan: ProtocolPlan) -> str:
    return json.dumps(plan.to_dict(), ensure_ascii=False, indent=2) + "\n"


def render_tex(plan: ProtocolPlan) -> str:
    lang = plan.lang
    esc = tex_escape
    out: list[str] = [
        r"\documentclass[11pt]{article}",
        r"\usepackage[margin=1in]{geometry}",
        r"\usepackage{booktabs}",
        r"\usepackage{longtable}",
        r"\usepackage{hyperref}",
        r"\usepackage[utf8]{inputenc}",
        r"\title{" + esc(_pick(plan.title_zh, plan.title_en, lang)) + "}",
        r"\author{Protocol writing scaffold}",
        r"\date{\today}",
        r"\begin{document}",
        r"\maketitle",
        r"\begin{quote}\small " + esc(_pick(BOUNDARY_ZH, BOUNDARY_EN, lang)) + r"\end{quote}",
        "",
        r"\section{" + esc(_pick("方案概览", "Protocol snapshot", lang)) + "}",
        r"\begin{tabular}{ll}",
        r"\toprule",
        esc(_pick("研究设计", "Design", lang)) + " & " + esc(_pick(plan.design.name_zh, plan.design.name_en, lang)) + r" \\",
        esc(_pick("报告规范", "Reporting standard", lang)) + " & " + esc(" / ".join(plan.design.standards)) + r" \\",
        esc(_pick("估计目标", "Estimand", lang)) + " & " + esc(_pick(plan.design.estimand_zh, plan.design.estimand_en, lang)) + r" \\",
        r"\bottomrule",
        r"\end{tabular}",
        "",
        r"\section{" + esc(_pick("PICO / PECO 要素", "PICO / PECO elements", lang)) + "}",
        r"\begin{itemize}",
    ]
    for letter, zh, en, value in plan.pico_values():
        out.append(r"  \item \textbf{" + esc(letter) + "} " + esc(_pick(zh, en, lang)) + ": " + esc(value))
    out.extend([r"\end{itemize}", ""])

    out.append(r"\section{" + esc(_pick("终点", "Endpoints", lang)) + "}")
    out.append(r"\textbf{" + esc(_pick("主要终点", "Primary endpoint", lang)) + "}: " + esc(_pick(plan.design.primary_outcome_zh, plan.design.primary_outcome_en, lang)))
    out.append("")
    out.append(r"\begin{itemize}")
    for item in (plan.design.secondary_outcomes_zh if lang == "zh" else plan.design.secondary_outcomes_en):
        out.append(r"  \item " + esc(item))
    out.append(r"\end{itemize}")
    out.append("")

    out.append(r"\section{" + esc(_pick("统计分析计划", "Statistical analysis plan", lang)) + "}")
    out.append(r"\begin{itemize}")
    for item in (plan.design.primary_analysis_zh if lang == "zh" else plan.design.primary_analysis_en):
        out.append(r"  \item " + esc(item))
    out.append(r"\end{itemize}")
    out.append("")

    out.append(r"\section{" + esc(_pick("样本量估算", "Sample-size estimation", lang)) + "}")
    out.append(esc(_pick(plan.sample_size.label_zh, plan.sample_size.label_en, lang)) + ": \\textbf{" + str(plan.sample_size.value) + "}")
    out.append("")
    out.append(r"\begin{verbatim}")
    out.append(_pick(plan.sample_size.detail_zh, plan.sample_size.detail_en, lang))
    out.append(r"\end{verbatim}")
    out.append("")

    out.append(r"\section{" + esc(_pick("PubMed 检索式", "PubMed query", lang)) + "}")
    out.append(r"\begin{verbatim}")
    out.append(plan.queries.pubmed_query)
    out.append(r"\end{verbatim}")
    out.append(r"\noindent\url{" + plan.queries.pubmed_url.replace("%", r"\%") + "}")
    out.append("")

    out.append(r"\section{" + esc(_pick("报告规范核对", "Reporting checklist", lang)) + "}")
    out.append(r"\begin{itemize}")
    for std in plan.standards:
        out.append(r"  \item " + esc(std.key + " — " + (std.name_zh if lang == "zh" else std.name_en)) + f" ({std.items})")
    out.append(r"\end{itemize}")
    out.append("")
    out.append(r"\end{document}")
    return "\n".join(out) + "\n"


def render(plan: ProtocolPlan, fmt: str) -> str:
    if fmt == "md":
        return render_markdown(plan)
    if fmt == "json":
        return render_json(plan)
    if fmt == "tex":
        return render_tex(plan)
    raise ValueError("format must be md, json or tex")


def render_designs_markdown(lang: str = "zh") -> str:
    from .designs import DESIGNS

    lines = [
        _pick("# 支持的 10 种临床研究设计", "# The ten supported study designs", lang),
        "",
        f"> {_pick(BOUNDARY_ZH, BOUNDARY_EN, lang)}",
        "",
        _pick("| 设计 | 名称 | 报告规范 | 核心统计方法 |", "| Design | Name | Reporting standard | Core methods |", lang),
        "| --- | --- | --- | --- |",
    ]
    for key in DESIGN_KEYS:
        design = DESIGNS[key]
        methods = design.primary_analysis_zh if lang == "zh" else design.primary_analysis_en
        lines.append(
            f"| `{key}` | {_pick(design.name_zh, design.name_en, lang)} | {' / '.join(design.standards)} | {methods[0]} |"
        )
    lines.extend(["", f"{_pick('完整核对单', 'Full checklists', lang)}: {CHECKLIST_SITE}", ""])
    return "\n".join(lines)


def render_designs_json() -> str:
    from .designs import DESIGNS

    payload = {
        "schema": "clinical-protocol-designs/v1",
        "designs": [DESIGNS[key].as_dict() for key in DESIGN_KEYS],
        "boundary": {"zh": BOUNDARY_ZH, "en": BOUNDARY_EN},
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def render_designs_tex(lang: str = "zh") -> str:
    from .designs import DESIGNS

    out = [
        r"\documentclass[11pt]{article}",
        r"\usepackage[margin=1in]{geometry}",
        r"\usepackage{longtable}",
        r"\begin{document}",
        r"\section*{" + tex_escape(_pick("支持的 10 种临床研究设计", "The ten supported study designs", lang)) + "}",
        r"\begin{longtable}{llll}",
        r"\hline",
        tex_escape(_pick("设计", "Design", lang)) + " & " + tex_escape(_pick("名称", "Name", lang)) + " & "
        + tex_escape(_pick("报告规范", "Standard", lang)) + " & " + tex_escape(_pick("核心统计方法", "Core method", lang)) + r" \\",
        r"\hline",
    ]
    for key in DESIGN_KEYS:
        design = DESIGNS[key]
        methods = design.primary_analysis_zh if lang == "zh" else design.primary_analysis_en
        out.append(
            tex_escape(key) + " & " + tex_escape(_pick(design.name_zh, design.name_en, lang)) + " & "
            + tex_escape(" / ".join(design.standards)) + " & " + tex_escape(methods[0]) + r" \\"
        )
    out.extend([r"\hline", r"\end{longtable}", r"\end{document}"])
    return "\n".join(out) + "\n"


def render_query_tex(query: QuerySet, lang: str = "zh") -> str:
    return "\n".join(
        [
            r"\documentclass[11pt]{article}",
            r"\usepackage[margin=1in]{geometry}",
            r"\usepackage{hyperref}",
            r"\begin{document}",
            r"\section*{" + tex_escape(_pick("PubMed / Europe PMC 检索式", "PubMed / Europe PMC query", lang)) + "}",
            tex_escape(_pick("研究设计", "Design", lang)) + ": " + tex_escape(query.design.key) + r"\\",
            tex_escape(_pick("MeSH 主题词", "MeSH term", lang)) + ": " + tex_escape(query.term),
            r"\subsection*{PubMed}",
            r"\begin{verbatim}",
            query.pubmed_query,
            r"\end{verbatim}",
            r"\noindent\url{" + query.pubmed_url.replace("%", r"\%") + "}",
            r"\subsection*{Europe PMC}",
            r"\begin{verbatim}",
            query.europepmc_query,
            r"\end{verbatim}",
            r"\noindent\url{" + query.europepmc_url.replace("%", r"\%") + "}",
            r"\end{document}",
        ]
    ) + "\n"


def render_query_markdown(query: QuerySet, lang: str = "zh") -> str:
    lines = [
        _pick("# PubMed / Europe PMC 检索式", "# PubMed / Europe PMC query", lang),
        "",
        f"> {_pick(BOUNDARY_ZH, BOUNDARY_EN, lang)}",
        "",
        f"- {_pick('研究设计', 'Design', lang)}: `{query.design.key}` — {_pick(query.design.name_zh, query.design.name_en, lang)}",
        f"- {_pick('MeSH 主题词', 'MeSH term', lang)}: {query.term}",
        "",
        "## PubMed",
        "",
        "```text",
        query.pubmed_query,
        "```",
        "",
        f"- {query.pubmed_url}",
        "",
        "## Europe PMC",
        "",
        "```text",
        query.europepmc_query,
        "```",
        "",
        f"- {query.europepmc_url}",
    ]
    if query.site_url:
        lines.extend(["", f"- {_pick('MeSH × 设计页', 'MeSH x design page', lang)}: {query.site_url}"])
    lines.extend(["", "---", "", _pick(BOUNDARY_ZH, BOUNDARY_EN, lang), ""])
    return "\n".join(lines)
