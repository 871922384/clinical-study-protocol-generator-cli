"""Assemble a structured study-protocol blueprint from CLI inputs."""

from __future__ import annotations

from dataclasses import dataclass, field

from .designs import CHECKLIST_SITE, DEFAULT_SITE, Design, ReportingStandard, get_design, standards_for
from .queries import QuerySet, build_queries, term_from_slug
from .sample_size import SampleSizeResult, estimate

#: Boundary statement attached to every rendered artifact.
BOUNDARY_ZH = (
    "边界声明：本方案为科研教学与方案撰写脚手架，只含占位与通用方法，"
    "不含任何患者级 PHI 字段，不替代伦理委员会/IRB 审查、统计师复核或临床诊疗建议。"
)
BOUNDARY_EN = (
    "Boundary: this blueprint is a research-teaching and protocol-writing scaffold. "
    "It contains placeholders and generic methods only, carries no patient-level PHI, "
    "and does not replace ethics/IRB review, a statistician's sign-off, or clinical advice."
)

_PICO_LABELS = {
    "rct": (("P", "研究人群", "Population"), ("I", "干预", "Intervention"), ("C", "对照", "Comparator"), ("O", "结局", "Outcome")),
    "meta-analysis": (("P", "研究人群", "Population"), ("I", "干预/暴露", "Intervention or exposure"), ("C", "对照", "Comparator"), ("O", "结局", "Outcome"), ("S", "研究设计", "Study design")),
    "systematic-review": (("P", "研究人群", "Population"), ("I", "干预/暴露", "Intervention or exposure"), ("C", "对照", "Comparator"), ("O", "结局", "Outcome"), ("S", "研究设计", "Study design")),
    "cohort": (("P", "研究人群", "Population"), ("E", "暴露", "Exposure"), ("C", "非暴露对照", "Unexposed comparator"), ("O", "结局", "Outcome")),
    "case-control": (("P", "源人群", "Source population"), ("E", "既往暴露", "Past exposure"), ("C", "对照来源", "Control source"), ("O", "病例定义", "Case definition")),
    "cross-sectional": (("P", "目标人群", "Target population"), ("E", "暴露/特征", "Exposure or characteristic"), ("C", "参照组", "Reference group"), ("O", "患病/状态", "Prevalence or status")),
    "diagnostic": (("P", "受检人群", "Population"), ("I", "待评价试验", "Index test"), ("R", "参考标准", "Reference standard"), ("T", "目标疾病", "Target condition")),
    "survival": (("P", "研究人群", "Population"), ("E", "暴露/干预", "Exposure or intervention"), ("C", "对照", "Comparator"), ("O", "时间-事件终点", "Time-to-event outcome")),
    "prediction-model": (("P", "开发与验证人群", "Development and validation population"), ("I", "候选预测因子", "Candidate predictors"), ("O", "预测结局", "Predicted outcome"), ("T", "预测时间窗", "Prediction horizon")),
    "case-report": (("P", "患者", "Patient"), ("I", "干预/暴露", "Intervention or exposure"), ("O", "结局", "Outcome"), ("T", "时间线", "Timeline")),
}

_TIMELINES = {
    "rct": (
        ("第 0–3 月", "方案定稿、注册、伦理与合同", "Protocol freeze, registration, ethics and contracts"),
        ("第 3–6 月", "中心启动、研究者培训、首例入组", "Site activation, training, first participant in"),
        ("第 6–24 月", "入组与随访、期中监查", "Enrolment, follow-up and interim monitoring"),
        ("第 24–27 月", "数据库锁定、主分析", "Database lock and primary analysis"),
        ("第 27–30 月", "投稿与 CONSORT 核对", "Submission and CONSORT checklist"),
    ),
    "meta-analysis": (
        ("第 0–1 月", "方案与 PRISMA-P 定稿、注册", "Protocol and PRISMA-P freeze, registration"),
        ("第 1–2 月", "多库检索、去重、双人筛选", "Multi-database search, deduplication, duplicate screening"),
        ("第 2–4 月", "数据提取、偏倚评估", "Data extraction and risk-of-bias assessment"),
        ("第 4–5 月", "合并分析、敏感性分析、GRADE", "Pooling, sensitivity analyses and GRADE"),
        ("第 5–6 月", "投稿与 PRISMA 2020 核对", "Submission and PRISMA 2020 checklist"),
    ),
    "systematic-review": (
        ("第 0–1 月", "方案与 PRISMA-P 定稿、注册", "Protocol and PRISMA-P freeze, registration"),
        ("第 1–2 月", "多库检索、去重、双人筛选", "Multi-database search, deduplication, duplicate screening"),
        ("第 2–4 月", "数据提取、偏倚评估、SWiM 综合框架", "Data extraction, risk of bias and the SWiM synthesis framework"),
        ("第 4–5 月", "叙述性综合、亚组与 GRADE", "Narrative synthesis, subgroup patterns and GRADE"),
        ("第 5–6 月", "投稿与 PRISMA 2020 核对", "Submission and PRISMA 2020 checklist"),
    ),
    "cohort": (
        ("第 0–3 月", "方案定稿、数据使用协议、伦理", "Protocol freeze, data-use agreements, ethics"),
        ("第 3–6 月", "队列构建、暴露与结局定义", "Cohort assembly, exposure and outcome definitions"),
        ("第 6–18 月", "随访与数据清理", "Follow-up and data cleaning"),
        ("第 18–21 月", "主分析与偏倚分析", "Primary and bias analyses"),
        ("第 21–24 月", "投稿与 STROBE 核对", "Submission and STROBE checklist"),
    ),
    "case-control": (
        ("第 0–3 月", "方案定稿、伦理与病例 ascertainment 计划", "Protocol freeze, ethics and case-ascertainment plan"),
        ("第 3–9 月", "病例与对照招募、暴露测量", "Case and control recruitment, exposure measurement"),
        ("第 9–12 月", "数据清理与匹配核查", "Data cleaning and matching checks"),
        ("第 12–15 月", "主分析与偏倚分析", "Primary and bias analyses"),
        ("第 15–18 月", "投稿与 STROBE 核对", "Submission and STROBE checklist"),
    ),
    "cross-sectional": (
        ("第 0–2 月", "方案定稿、抽样框与伦理", "Protocol freeze, sampling frame and ethics"),
        ("第 2–5 月", "现场调查与数据采集", "Field survey and data collection"),
        ("第 5–7 月", "加权、清理与患病率估计", "Weighting, cleaning and prevalence estimation"),
        ("第 7–9 月", "关联分析与敏感性分析", "Association and sensitivity analyses"),
        ("第 9–10 月", "投稿与 STROBE 核对", "Submission and STROBE checklist"),
    ),
    "diagnostic": (
        ("第 0–3 月", "方案定稿、参考标准与伦理", "Protocol freeze, reference standard and ethics"),
        ("第 3–9 月", "连续入组、待评价试验与参考标准检测", "Consecutive enrolment, index test and reference standard"),
        ("第 9–12 月", "盲法核查与 2×2 表构建", "Blinding audit and 2x2 table construction"),
        ("第 12–15 月", "准确性、ROC 与 DCA 分析", "Accuracy, ROC and DCA analyses"),
        ("第 15–18 月", "投稿与 STARD 核对", "Submission and STARD checklist"),
    ),
    "survival": (
        ("第 0–3 月", "方案定稿、时间起点与伦理", "Protocol freeze, time origin and ethics"),
        ("第 3–18 月", "入组、随访与事件裁定", "Enrolment, follow-up and event adjudication"),
        ("第 18–24 月", "数据锁定与 PH 假设检验", "Data lock and proportional-hazards check"),
        ("第 24–27 月", "KM/Cox/RMST 主分析", "KM/Cox/RMST primary analysis"),
        ("第 27–30 月", "投稿与 STROBE/CONSORT 核对", "Submission and STROBE/CONSORT checklist"),
    ),
    "prediction-model": (
        ("第 0–3 月", "方案定稿、预测因子与伦理", "Protocol freeze, predictors and ethics"),
        ("第 3–12 月", "开发队列数据锁定", "Development cohort data lock"),
        ("第 12–18 月", "模型构建、内部验证与校准", "Model development, internal validation and calibration"),
        ("第 18–24 月", "外部验证与再校准", "External validation and recalibration"),
        ("第 24–27 月", "投稿与 TRIPOD 核对", "Submission and TRIPOD checklist"),
    ),
    "case-report": (
        ("第 0–1 月", "知情同意、时间线与资料整理", "Informed consent, timeline and record assembly"),
        ("第 1–2 月", "诊断推理与替代解释核查", "Diagnostic reasoning and alternative explanations"),
        ("第 2–3 月", "CARE 逐项核对与文献对照", "CARE item-by-item check and literature comparison"),
        ("第 3–4 月", "患者视角、投稿与同行评审", "Patient perspective, submission and peer review"),
    ),
}


@dataclass(frozen=True)
class ProtocolPlan:
    design: Design
    topic: str
    population: str
    intervention: str
    comparator: str
    outcome: str
    lang: str
    mesh_slug: str | None
    queries: QuerySet
    sample_size: SampleSizeResult
    standards: tuple[ReportingStandard, ...] = field(default_factory=tuple)

    @property
    def title_zh(self) -> str:
        return f"{self.topic}：一项{self.design.name_zh}研究方案"

    @property
    def title_en(self) -> str:
        return f"{self.topic}: protocol for a {self.design.name_en.lower()}"

    @property
    def pico_labels(self) -> tuple[tuple[str, str, str], ...]:
        return _PICO_LABELS[self.design.key]

    @property
    def timeline(self) -> tuple[tuple[str, str, str], ...]:
        return _TIMELINES[self.design.key]

    def pico_values(self) -> tuple[tuple[str, str, str, str], ...]:
        """Return ``(letter, label_zh, label_en, value)`` rows."""
        if self.design.key == "prediction-model":
            values = [self.population, self.intervention, self.outcome, self.comparator]
        else:
            values = [self.population, self.intervention, self.comparator, self.outcome]
        if self.design.key in ("meta-analysis", "systematic-review"):
            values.append("随机对照试验与前瞻性队列（待定）" if self.lang == "zh" else "RCTs and prospective cohorts (to be confirmed)")
        rows = []
        for (letter, zh, en), value in zip(self.pico_labels, values):
            rows.append((letter, zh, en, value))
        return tuple(rows)

    def site_links(self) -> dict[str, str]:
        base = DEFAULT_SITE
        links = {"checklists": CHECKLIST_SITE, "mesh_design": ""}
        if self.mesh_slug:
            prefix = "" if self.lang == "zh" else f"/{self.lang}"
            links["mesh_design"] = f"{base}{prefix}/mesh/{self.mesh_slug}/design/{self.design.key}/"
        return links

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": "clinical-protocol/v1",
            "lang": self.lang,
            "design": self.design.as_dict(),
            "title": {"zh": self.title_zh, "en": self.title_en},
            "topic": self.topic,
            "pico": [
                {"letter": letter, "label_zh": zh, "label_en": en, "value": value}
                for letter, zh, en, value in self.pico_values()
            ],
            "eligibility": {
                "inclusion": [
                    "年龄、诊断与知情同意等纳入条件（待方案会确定）"
                    if self.lang == "zh"
                    else "Age, diagnosis and consent criteria (to be fixed at protocol meeting)"
                ],
                "exclusion": [
                    "合并症、既往治疗与妊娠等排除条件（待方案会确定）"
                    if self.lang == "zh"
                    else "Comorbidity, prior treatment and pregnancy exclusions (to be fixed at protocol meeting)"
                ],
            },
            "endpoints": {
                "primary": {
                    "zh": self.design.primary_outcome_zh,
                    "en": self.design.primary_outcome_en,
                    "measured": self.outcome,
                },
                "secondary_zh": list(self.design.secondary_outcomes_zh),
                "secondary_en": list(self.design.secondary_outcomes_en),
            },
            "reporting_standards": [std.as_dict() for std in self.standards],
            "statistics": {
                "estimand_zh": self.design.estimand_zh,
                "estimand_en": self.design.estimand_en,
                "primary_zh": list(self.design.primary_analysis_zh),
                "primary_en": list(self.design.primary_analysis_en),
                "sensitivity_zh": list(self.design.sensitivity_zh),
                "sensitivity_en": list(self.design.sensitivity_en),
            },
            "sample_size": self.sample_size.as_dict(),
            "queries": self.queries.as_dict(),
            "timeline": [
                {"period": period, "zh": zh, "en": en} for period, zh, en in self.timeline
            ],
            "links": self.site_links(),
            "boundary": {"zh": BOUNDARY_ZH, "en": BOUNDARY_EN},
        }


def build_plan(
    design: str,
    topic: str,
    population: str,
    intervention: str,
    comparator: str,
    outcome: str,
    *,
    lang: str = "zh",
    mesh_slug: str | None = None,
    alpha: float = 0.05,
    power: float = 0.8,
    dropout: float = 0.0,
) -> ProtocolPlan:
    catalogue = get_design(design)
    if lang not in ("zh", "en"):
        raise ValueError("lang must be 'zh' or 'en'")
    if not topic.strip():
        raise ValueError("topic must be non-empty")
    term = term_from_slug(mesh_slug) if mesh_slug else topic
    queries = build_queries(design, term, slug=mesh_slug, lang=lang)
    size = estimate(catalogue.sample_size_method, alpha=alpha, power=power, dropout=dropout)
    return ProtocolPlan(
        design=catalogue,
        topic=topic.strip(),
        population=population.strip() or "待定 / to be confirmed",
        intervention=intervention.strip() or "待定 / to be confirmed",
        comparator=comparator.strip() or "待定 / to be confirmed",
        outcome=outcome.strip() or "待定 / to be confirmed",
        lang=lang,
        mesh_slug=mesh_slug,
        queries=queries,
        sample_size=size,
        standards=standards_for(catalogue),
    )
