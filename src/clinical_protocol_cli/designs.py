"""Catalogue of the ten supported clinical study designs.

The ten design keys are the same ones used by the public
``global.jikeyan.cn`` MeSH x design matrix, so every generated link and query
resolves against a real page. The PubMed fragments are the exact NLM Boolean
blocks used by that matrix; the Europe PMC blocks are their free-text
equivalents.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

#: Canonical site used for generated links.
DEFAULT_SITE = "https://global.jikeyan.cn"
CHECKLIST_SITE = "https://jikeyan.cn/checklists/"


@dataclass(frozen=True)
class ReportingStandard:
    """A reporting guideline and its chapter-level checklist map."""

    key: str
    name_zh: str
    name_en: str
    items: int
    sections: tuple[tuple[str, str, str], ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "key": self.key,
            "name_zh": self.name_zh,
            "name_en": self.name_en,
            "items": self.items,
            "sections": [
                {"id": sid, "title_zh": zh, "title_en": en} for sid, zh, en in self.sections
            ],
        }


@dataclass(frozen=True)
class Design:
    """Everything the generator needs to know about one study design."""

    key: str
    name_zh: str
    name_en: str
    family_zh: str
    family_en: str
    standards: tuple[str, ...]
    estimand_zh: str
    estimand_en: str
    primary_outcome_zh: str
    primary_outcome_en: str
    secondary_outcomes_zh: tuple[str, ...]
    secondary_outcomes_en: tuple[str, ...]
    primary_analysis_zh: tuple[str, ...]
    primary_analysis_en: tuple[str, ...]
    sensitivity_zh: tuple[str, ...]
    sensitivity_en: tuple[str, ...]
    pubmed: str
    europepmc: str
    sample_size_method: str
    notes_zh: tuple[str, ...] = field(default_factory=tuple)
    notes_en: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, object]:
        return {
            "key": self.key,
            "name_zh": self.name_zh,
            "name_en": self.name_en,
            "family_zh": self.family_zh,
            "family_en": self.family_en,
            "standards": list(self.standards),
            "estimand_zh": self.estimand_zh,
            "estimand_en": self.estimand_en,
            "primary_outcome_zh": self.primary_outcome_zh,
            "primary_outcome_en": self.primary_outcome_en,
            "secondary_outcomes_zh": list(self.secondary_outcomes_zh),
            "secondary_outcomes_en": list(self.secondary_outcomes_en),
            "primary_analysis_zh": list(self.primary_analysis_zh),
            "primary_analysis_en": list(self.primary_analysis_en),
            "sensitivity_zh": list(self.sensitivity_zh),
            "sensitivity_en": list(self.sensitivity_en),
            "pubmed": self.pubmed,
            "europepmc": self.europepmc,
            "sample_size_method": self.sample_size_method,
            "notes_zh": list(self.notes_zh),
            "notes_en": list(self.notes_en),
        }


_STANDARDS: dict[str, ReportingStandard] = {
    "CONSORT": ReportingStandard(
        key="CONSORT",
        name_zh="CONSORT 2010 随机对照试验报告规范",
        name_en="CONSORT 2010 statement for randomised trials",
        items=25,
        sections=(
            ("title-abstract", "标题与摘要", "Title and abstract"),
            ("introduction", "引言：背景与目的", "Introduction: background and objectives"),
            ("methods", "方法：设计、受试者、干预、结局、样本量、随机化、盲法、统计", "Methods: design, participants, interventions, outcomes, sample size, randomisation, blinding, statistics"),
            ("results", "结果：受试者流程、基线、结局估计、辅助分析、危害", "Results: participant flow, baseline data, outcome estimates, ancillary analyses, harms"),
            ("discussion", "讨论：解释、外推性、局限性", "Discussion: interpretation, generalisability, limitations"),
            ("other", "其他信息：注册、方案、资助、数据共享", "Other information: registration, protocol, funding, data sharing"),
        ),
    ),
    "SPIRIT": ReportingStandard(
        key="SPIRIT",
        name_zh="SPIRIT 2013 试验方案规范",
        name_en="SPIRIT 2013 statement for trial protocols",
        items=33,
        sections=(
            ("administrative", "行政信息：标题、注册、方案版本、资助、角色", "Administrative information: title, registration, protocol version, funding, roles"),
            ("introduction", "引言：背景与理由", "Introduction: background and rationale"),
            ("objectives", "目的与假设", "Objectives and hypotheses"),
            ("design", "试验设计", "Trial design"),
            ("participants", "受试者：纳排标准、招募", "Participants: eligibility, recruitment"),
            ("interventions", "干预与对照", "Interventions and comparator"),
            ("outcomes", "结局与时间点", "Outcomes and time points"),
            ("sample-size", "样本量", "Sample size"),
            ("randomisation", "随机化与盲法", "Randomisation and blinding"),
            ("data", "数据收集、管理与统计方法", "Data collection, management and statistical methods"),
            ("monitoring", "监查与危害报告", "Monitoring and harms reporting"),
            ("ethics", "伦理与传播", "Ethics and dissemination"),
        ),
    ),
    "PRISMA": ReportingStandard(
        key="PRISMA",
        name_zh="PRISMA 2020 系统综述报告规范",
        name_en="PRISMA 2020 statement for systematic reviews",
        items=27,
        sections=(
            ("title-abstract", "标题与摘要", "Title and abstract"),
            ("introduction", "引言：理由与目的", "Introduction: rationale and objectives"),
            ("methods", "方法：纳排、检索、筛选、数据提取、偏倚、效应量、合并、报告偏倚、确定性", "Methods: eligibility, search, selection, extraction, bias, effect measures, synthesis, reporting bias, certainty"),
            ("results", "结果：研究选择、特征、偏倚、单项结果、合并结果、报告偏倚、确定性", "Results: study selection, characteristics, bias, individual results, syntheses, reporting bias, certainty"),
            ("discussion", "讨论：解释、局限性、结论", "Discussion: interpretation, limitations, conclusions"),
            ("other", "其他信息：注册、方案、资助、数据与代码", "Other information: registration, protocol, funding, data and code"),
        ),
    ),
    "PRISMA-P": ReportingStandard(
        key="PRISMA-P",
        name_zh="PRISMA-P 2015 系统综述方案规范",
        name_en="PRISMA-P 2015 statement for systematic review protocols",
        items=26,
        sections=(
            ("administrative", "行政信息：注册、作者、贡献、资助", "Administrative information: registration, authors, contributions, funding"),
            ("introduction", "引言：理由与目的", "Introduction: rationale and objectives"),
            ("methods", "方法：纳排、信息来源、检索策略、筛选、数据提取、偏倚、效应量、合并、报告偏倚、确定性", "Methods: eligibility, information sources, search strategy, selection, extraction, bias, effect measures, synthesis, reporting bias, certainty"),
            ("review", "综述完成与更新计划", "Review completion and update plan"),
        ),
    ),
    "STROBE": ReportingStandard(
        key="STROBE",
        name_zh="STROBE 观察性研究报告规范",
        name_en="STROBE statement for observational studies",
        items=22,
        sections=(
            ("title-abstract", "标题与摘要", "Title and abstract"),
            ("introduction", "引言：背景与目的", "Introduction: background and objectives"),
            ("methods", "方法：设计、场所、参与者、变量、数据来源、偏倚、样本量、定量变量、统计方法", "Methods: design, setting, participants, variables, data sources, bias, sample size, quantitative variables, statistics"),
            ("results", "结果：参与者、描述性数据、结局、主要结果、其他分析", "Results: participants, descriptive data, outcomes, main results, other analyses"),
            ("discussion", "讨论：关键结果、局限性、解释、外推性", "Discussion: key results, limitations, interpretation, generalisability"),
            ("other", "其他信息：资助", "Other information: funding"),
        ),
    ),
    "STARD": ReportingStandard(
        key="STARD",
        name_zh="STARD 2015 诊断准确性研究报告规范",
        name_en="STARD 2015 statement for diagnostic accuracy studies",
        items=30,
        sections=(
            ("title-abstract", "标题与摘要", "Title and abstract"),
            ("introduction", "引言：理由与目的", "Introduction: rationale and objectives"),
            ("methods", "方法：受试者、待评价试验、参考标准、偏倚、研究流程、样本量、盲法、统计分析", "Methods: participants, index test, reference standard, bias, flow, sample size, blinding, statistics"),
            ("results", "结果：受试者流程、基线、诊断准确性、不确定性", "Results: participant flow, baseline, diagnostic accuracy, uncertainty"),
            ("discussion", "讨论：局限性、实际意义", "Discussion: limitations, clinical implications"),
            ("other", "其他信息：注册、资助、数据共享", "Other information: registration, funding, data sharing"),
        ),
    ),
    "TRIPOD": ReportingStandard(
        key="TRIPOD",
        name_zh="TRIPOD 2015 临床预测模型报告规范",
        name_en="TRIPOD 2015 statement for prediction models",
        items=27,
        sections=(
            ("title-abstract", "标题与摘要", "Title and abstract"),
            ("introduction", "引言：背景与目的", "Introduction: background and objectives"),
            ("methods", "方法：数据来源、参与者、结局、预测因子、样本量、缺失数据、模型构建、性能、再校准", "Methods: sources, participants, outcome, predictors, sample size, missing data, model development, performance, recalibration"),
            ("results", "结果：参与者流程、模型构建、性能、更新", "Results: participant flow, model development, performance, updating"),
            ("discussion", "讨论：局限性、解释、实际应用", "Discussion: limitations, interpretation, clinical use"),
            ("other", "其他信息：注册、资助、数据与代码", "Other information: registration, funding, data and code"),
        ),
    ),
    "CARE": ReportingStandard(
        key="CARE",
        name_zh="CARE 2013 病例报告报告规范",
        name_en="CARE 2013 statement for case reports",
        items=13,
        sections=(
            ("title-abstract", "标题与摘要：病例的新颖点与要点", "Title and abstract: novelty and key points"),
            ("keywords", "关键词", "Keywords"),
            ("introduction", "引言：背景与病例价值", "Introduction: background and why the case matters"),
            ("patient-information", "患者信息：人口学、主诉、既往史", "Patient information: demographics, presentation, history"),
            ("clinical-findings", "临床发现：查体与重要检查", "Clinical findings: examination and key investigations"),
            ("timeline", "时间线：按日期或阶段梳理", "Timeline: dated or staged course"),
            ("diagnostic-assessment", "诊断评估：鉴别诊断与推理", "Diagnostic assessment: differential and reasoning"),
            ("therapeutic-intervention", "治疗干预：方案、剂量与调整", "Therapeutic intervention: regimen, dose and changes"),
            ("follow-up", "随访与结局", "Follow-up and outcomes"),
            ("discussion", "讨论：证据、局限与教训", "Discussion: evidence, limitations and lessons"),
            ("patient-perspective", "患者视角", "Patient perspective"),
            ("informed-consent", "知情同意", "Informed consent"),
            ("other", "其他：利益冲突与资助", "Other: conflicts of interest and funding"),
        ),
    ),
}

#: Exact NLM Boolean blocks used by the public MeSH x design matrix.
DESIGN_QUERIES: Mapping[str, str] = {
    "rct": (
        'Randomized Controlled Trial[ptyp] OR "randomized controlled trial"[tiab] '
        'OR randomised[tiab] OR "random allocation"[tiab] OR placebo[tiab]'
    ),
    "meta-analysis": (
        'Meta-Analysis[ptyp] OR Systematic Review[ptyp] OR "meta-analysis"[tiab] '
        'OR "systematic review"[tiab]'
    ),
    "systematic-review": (
        '"Systematic Review"[ptyp] OR "systematic review"[tiab] '
        'OR "systematic reviews as topic"[MeSH Terms] OR PRISMA[tiab] '
        'OR "scoping review"[tiab]'
    ),
    "cohort": (
        "Cohort Studies[MeSH Terms] OR cohort[tiab] OR longitudinal[tiab] "
        "OR prospective[tiab] OR retrospective[tiab]"
    ),
    "case-control": (
        'Case-Control Studies[MeSH Terms] OR "case-control"[tiab] '
        'OR "odds ratio"[tiab] OR "matched controls"[tiab]'
    ),
    "cross-sectional": (
        '"Cross-Sectional Studies"[MeSH Terms] OR "cross-sectional"[tiab] '
        'OR "prevalence study"[tiab] OR "cross-sectional study"[tiab]'
    ),
    "diagnostic": (
        '"Diagnostic Techniques and Procedures"[MeSH Terms] '
        'OR "Sensitivity and Specificity"[MeSH Terms] '
        'OR "diagnostic accuracy"[tiab] OR sensitivity[tiab] OR specificity[tiab]'
    ),
    "survival": (
        '"Survival Analysis"[MeSH Terms] OR "Kaplan-Meier"[tiab] '
        'OR "hazard ratio"[tiab] OR "proportional hazards"[tiab] OR survival[tiab]'
    ),
    "prediction-model": (
        '"Models, Statistical"[MeSH Terms] OR "prediction model"[tiab] '
        'OR "clinical prediction rule"[tiab] OR "risk prediction"[tiab] '
        'OR "risk score"[tiab] OR nomogram[tiab]'
    ),
    "case-report": (
        '"Case Reports"[ptyp] OR "case report"[tiab] OR "case series"[tiab] '
        'OR "case reports as topic"[MeSH Terms]'
    ),
}

#: Free-text Europe PMC equivalents of the PubMed blocks above.
EUROPEPMC_QUERIES: Mapping[str, str] = {
    "rct": (
        '(TITLE_ABS:"randomized controlled trial" OR TITLE_ABS:randomised '
        'OR TITLE_ABS:randomized OR TITLE_ABS:placebo)'
    ),
    "meta-analysis": (
        '(TITLE_ABS:"meta-analysis" OR TITLE_ABS:"systematic review")'
    ),
    "systematic-review": (
        '(TITLE_ABS:"systematic review" OR TITLE_ABS:PRISMA '
        'OR TITLE_ABS:"scoping review")'
    ),
    "cohort": (
        '(TITLE_ABS:cohort OR TITLE_ABS:longitudinal OR TITLE_ABS:prospective '
        "OR TITLE_ABS:retrospective)"
    ),
    "case-control": (
        '(TITLE_ABS:"case-control" OR TITLE_ABS:"odds ratio" '
        'OR TITLE_ABS:"matched controls")'
    ),
    "cross-sectional": (
        '(TITLE_ABS:"cross-sectional" OR TITLE_ABS:prevalence)'
    ),
    "diagnostic": (
        '(TITLE_ABS:"diagnostic accuracy" OR TITLE_ABS:sensitivity '
        "OR TITLE_ABS:specificity)"
    ),
    "survival": (
        '(TITLE_ABS:"Kaplan-Meier" OR TITLE_ABS:"hazard ratio" '
        'OR TITLE_ABS:"proportional hazards" OR TITLE_ABS:survival)'
    ),
    "prediction-model": (
        '(TITLE_ABS:"prediction model" OR TITLE_ABS:"clinical prediction rule" '
        'OR TITLE_ABS:"risk prediction" OR TITLE_ABS:"risk score" '
        "OR TITLE_ABS:nomogram)"
    ),
    "case-report": (
        '(PUB_TYPE:"Case Reports" OR TITLE_ABS:"case report" '
        'OR TITLE_ABS:"case series")'
    ),
}


def _d(
    key: str,
    name_zh: str,
    name_en: str,
    family_zh: str,
    family_en: str,
    standards: tuple[str, ...],
    estimand_zh: str,
    estimand_en: str,
    primary_outcome_zh: str,
    primary_outcome_en: str,
    secondary_zh: tuple[str, ...],
    secondary_en: tuple[str, ...],
    primary_zh: tuple[str, ...],
    primary_en: tuple[str, ...],
    sensitivity_zh: tuple[str, ...],
    sensitivity_en: tuple[str, ...],
    sample_size_method: str,
    notes_zh: tuple[str, ...] = (),
    notes_en: tuple[str, ...] = (),
) -> Design:
    return Design(
        key=key,
        name_zh=name_zh,
        name_en=name_en,
        family_zh=family_zh,
        family_en=family_en,
        standards=standards,
        estimand_zh=estimand_zh,
        estimand_en=estimand_en,
        primary_outcome_zh=primary_outcome_zh,
        primary_outcome_en=primary_outcome_en,
        secondary_outcomes_zh=secondary_zh,
        secondary_outcomes_en=secondary_en,
        primary_analysis_zh=primary_zh,
        primary_analysis_en=primary_en,
        sensitivity_zh=sensitivity_zh,
        sensitivity_en=sensitivity_en,
        pubmed=DESIGN_QUERIES[key],
        europepmc=EUROPEPMC_QUERIES[key],
        sample_size_method=sample_size_method,
        notes_zh=notes_zh,
        notes_en=notes_en,
    )


DESIGNS: dict[str, Design] = {
    "rct": _d(
        "rct",
        "随机对照试验",
        "Randomized controlled trial",
        "干预性研究",
        "Interventional study",
        ("CONSORT", "SPIRIT"),
        "意向治疗（ITT）人群中的平均因果效应",
        "Average causal effect in the intention-to-treat population",
        "预设主要终点在组间的绝对差或相对风险",
        "Between-arm difference in the prespecified primary endpoint",
        (
            "关键次要终点（如生活质量、住院时长）",
            "安全性/不良事件发生率",
            "亚组与交互作用探索",
        ),
        (
            "Key secondary endpoints (e.g. quality of life, length of stay)",
            "Safety and adverse-event incidence",
            "Exploratory subgroup and interaction analyses",
        ),
        (
            "ITT 主分析；连续终点用协变量调整 ANCOVA，二分类终点用稳健 Poisson 或 logistic 回归报告 RR/OR",
            "重复测量终点用混合效应模型（MMRM）",
            "时间-事件终点用 Kaplan-Meier 与 Cox 比例风险模型",
        ),
        (
            "ITT primary analysis; ANCOVA for continuous endpoints and robust Poisson or logistic regression for binary endpoints (RR/OR)",
            "Mixed-effects model with repeated measures (MMRM) for longitudinal endpoints",
            "Kaplan-Meier and Cox proportional hazards for time-to-event endpoints",
        ),
        (
            "符合方案集（PP）分析",
            "多重插补处理缺失终点",
            "E-value 或未测量混杂的定量偏倚分析",
        ),
        (
            "Per-protocol analysis",
            "Multiple imputation for missing endpoints",
            "E-value or quantitative bias analysis for unmeasured confounding",
        ),
        "two_proportions",
        ("必须报告分配隐藏、盲法与随机化序列生成方式", "注册号与方案版本须在首例入组前确定"),
        ("Report allocation concealment, blinding and sequence generation", "Registration and protocol version must be fixed before first enrolment"),
    ),
    "meta-analysis": _d(
        "meta-analysis",
        "系统综述与 Meta 分析",
        "Systematic review and meta-analysis",
        "二次研究",
        "Evidence synthesis",
        ("PRISMA", "PRISMA-P"),
        "合并后的相对效应量（OR/RR/HR）或标准化均数差",
        "Pooled relative effect (OR/RR/HR) or standardised mean difference",
        "主要结局的合并效应量及其 95% 置信区间",
        "Pooled effect for the primary outcome with its 95% confidence interval",
        (
            "异质性（I²、τ²、Q）",
            "亚组与 meta 回归",
            "发表偏倚与小样本效应",
            "证据确定性（GRADE）",
        ),
        (
            "Heterogeneity (I², τ², Q)",
            "Subgroup and meta-regression",
            "Publication bias and small-study effects",
            "Certainty of evidence (GRADE)",
        ),
        (
            "随机效应模型（DerSimonian-Laird 或 REML）为主分析",
            "二分类结局用 Mantel-Haenszel 或逆方差法合并 OR/RR",
            "连续结局用 Hedges' g 合并",
        ),
        (
            "Random-effects model (DerSimonian-Laird or REML) as primary analysis",
            "Mantel-Haenszel or inverse-variance pooling of OR/RR for binary outcomes",
            "Hedges' g pooling for continuous outcomes",
        ),
        (
            "固定效应模型对照",
            "留一法（leave-one-out）敏感性分析",
            "Egger 检验与剪补法",
            "限制性最大似然（REML）替代 τ² 估计",
        ),
        (
            "Fixed-effect model comparison",
            "Leave-one-out sensitivity analysis",
            "Egger's test and trim-and-fill",
            "Restricted maximum likelihood (REML) as an alternative τ² estimator",
        ),
        "pooled_precision",
        ("检索策略须可复现并附完整布尔式与检索日期", "双人独立筛选与数据提取，分歧由第三人裁决"),
        ("Search strategy must be reproducible with the full Boolean string and search date", "Duplicate independent screening and extraction, with a third reviewer resolving disagreements"),
    ),
    "cohort": _d(
        "cohort",
        "队列研究",
        "Cohort study",
        "观察性研究",
        "Observational study",
        ("STROBE",),
        "暴露组与非暴露组的发病风险比或风险差",
        "Risk ratio or risk difference between exposed and unexposed groups",
        "预设暴露与主要结局的关联（RR/HR）",
        "Association between the prespecified exposure and primary outcome (RR/HR)",
        (
            "剂量-反应关系",
            "竞争风险",
            "效应修饰",
            "失访与删失描述",
        ),
        (
            "Dose-response relationship",
            "Competing risks",
            "Effect modification",
            "Loss to follow-up and censoring",
        ),
        (
            "Cox 比例风险模型报告 HR，或以 log-binomial / 稳健 Poisson 报告 RR",
            "倾向评分加权或匹配控制混杂",
            "按预设混杂因素调整",
        ),
        (
            "Cox proportional hazards for HR, or log-binomial / robust Poisson for RR",
            "Propensity-score weighting or matching to control confounding",
            "Adjustment for prespecified confounders",
        ),
        (
            "E-value 定量偏倚分析",
            "负对照结局",
            "不同随访窗口与滞后暴露分析",
            "竞争风险 Fine-Gray 模型",
        ),
        (
            "E-value quantitative bias analysis",
            "Negative-control outcome",
            "Alternative follow-up windows and lagged exposure",
            "Fine-Gray competing-risks model",
        ),
        "two_proportions",
        ("必须说明随访起点、结局 ascertainment 与失访处理", "需预先声明混杂因素与中介因素"),
        ("State follow-up origin, outcome ascertainment and loss-to-follow-up handling", "Prespecify confounders separately from mediators"),
    ),
    "case-control": _d(
        "case-control",
        "病例对照研究",
        "Case-control study",
        "观察性研究",
        "Observational study",
        ("STROBE",),
        "暴露与病例状态的关联比值比（OR）",
        "Exposure-disease odds ratio (OR)",
        "主要暴露的 OR 及其 95% 置信区间",
        "OR for the primary exposure with its 95% confidence interval",
        (
            "剂量-反应",
            "按匹配因素分层",
            "多暴露联合效应",
        ),
        (
            "Dose-response",
            "Stratification by matching factors",
            "Joint effects of multiple exposures",
        ),
        (
            "条件 logistic 回归（匹配设计）报告 OR",
            "非条件 logistic 回归用于频数匹配或频率设计",
            "按预设混杂因素调整",
        ),
        (
            "Conditional logistic regression for matched designs (OR)",
            "Unconditional logistic regression for frequency-matched designs",
            "Adjustment for prespecified confounders",
        ),
        (
            "不同对照选择策略",
            "E-value 偏倚分析",
            "排除早期病例或反向因果",
        ),
        (
            "Alternative control-selection strategies",
            "E-value bias analysis",
            "Excluding early cases or addressing reverse causation",
        ),
        "two_proportions",
        ("须说明病例定义、对照来源与匹配比例", "避免伯克森偏倚与生存偏倚的论证"),
        ("State the case definition, control source and matching ratio", "Argue explicitly against Berkson and survival bias"),
    ),
    "cross-sectional": _d(
        "cross-sectional",
        "横断面现况研究",
        "Cross-sectional study",
        "观察性研究",
        "Observational study",
        ("STROBE",),
        "目标人群中某时点的患病率或关联强度",
        "Point prevalence or association in the target population",
        "主要结局的患病率及其 95% 置信区间",
        "Prevalence of the primary outcome with its 95% confidence interval",
        (
            "按人口学特征分层患病率",
            "与暴露的横断面关联",
            "无应答与抽样权重分析",
        ),
        (
            "Prevalence by demographic stratum",
            "Cross-sectional association with exposures",
            "Non-response and sampling-weight analysis",
        ),
        (
            "患病率用 Wilson 或 Clopper-Pearson 区间",
            "关联分析用稳健 Poisson 报告 PR，避免 logistic OR 高估",
            "复杂抽样时使用抽样权重",
        ),
        (
            "Wilson or Clopper-Pearson intervals for prevalence",
            "Robust Poisson for prevalence ratios rather than odds ratios",
            "Sampling weights for complex survey designs",
        ),
        (
            "按抽样设计加权",
            "无应答偏倚分析",
            "不同患病率定义（自报 vs 确诊）",
        ),
        (
            "Weighting by sampling design",
            "Non-response bias analysis",
            "Alternative prevalence definitions (self-report vs confirmed)",
        ),
        "single_proportion",
        ("横断面设计不能推断时序或因果", "需报告应答率与抽样框"),
        ("Cross-sectional design cannot establish temporality or causation", "Report response rate and sampling frame"),
    ),
    "diagnostic": _d(
        "diagnostic",
        "诊断准确性研究",
        "Diagnostic accuracy study",
        "诊断研究",
        "Diagnostic study",
        ("STARD",),
        "待评价试验相对参考标准的敏感度、特异度与 AUC",
        "Sensitivity, specificity and AUC of the index test against the reference standard",
        "主要诊断阈值下的敏感度、特异度与 AUC",
        "Sensitivity, specificity and AUC at the prespecified threshold",
        (
            "阳性/阴性预测值与似然比",
            "决策曲线分析（DCA）",
            "阈值敏感性分析",
            "观察者间一致性",
        ),
        (
            "Predictive values and likelihood ratios",
            "Decision curve analysis (DCA)",
            "Threshold sensitivity analysis",
            "Inter-observer agreement",
        ),
        (
            "2×2 表计算敏感度/特异度，Clopper-Pearson 或 Wilson 区间",
            "ROC 曲线与 DeLong 方法估计 AUC 及区间",
            "预先设定的单一阈值作为主分析",
        ),
        (
            "2x2 sensitivity/specificity with Clopper-Pearson or Wilson intervals",
            "ROC curve and DeLong AUC with confidence intervals",
            "Prespecified single threshold as primary analysis",
        ),
        (
            "不同阈值下的敏感度/特异度曲线",
            "DCA 净获益",
            "参考标准不完美时的 latent-class 分析",
        ),
        (
            "Sensitivity/specificity across thresholds",
            "Net benefit by decision curve analysis",
            "Latent-class analysis when the reference standard is imperfect",
        ),
        "diagnostic_accuracy",
        ("须报告参考标准、盲法与不可解释结果的处理", "避免仅纳入确诊人群造成的谱偏倚"),
        ("Report the reference standard, blinding and handling of indeterminate results", "Avoid spectrum bias from enrolling only confirmed cases"),
    ),
    "survival": _d(
        "survival",
        "生存分析（队列或试验）",
        "Survival analysis (cohort or trial)",
        "时间-事件研究",
        "Time-to-event study",
        ("STROBE", "CONSORT"),
        "组间生存分布差异或风险比（HR）",
        "Difference in survival distributions or hazard ratio (HR)",
        "主要时间-事件终点的 HR 与生存曲线",
        "HR and survival curves for the primary time-to-event endpoint",
        (
            "中位生存时间与里程碑生存率",
            "限制性平均生存时间（RMST）",
            "竞争风险累积发生率",
            "比例风险假设检验",
        ),
        (
            "Median survival and milestone survival",
            "Restricted mean survival time (RMST)",
            "Cumulative incidence under competing risks",
            "Proportional-hazards assumption check",
        ),
        (
            "Kaplan-Meier 估计生存曲线，log-rank 检验组间差异",
            "Cox 比例风险模型报告 HR 并检验 PH 假设",
            "中位随访时间用反向 Kaplan-Meier 估计",
        ),
        (
            "Kaplan-Meier curves with the log-rank test",
            "Cox proportional hazards for HR with a PH assumption check",
            "Reverse Kaplan-Meier for median follow-up",
        ),
        (
            "RMST 差值与比值",
            "竞争风险 Fine-Gray 或病因特异性 Cox",
            "时间依赖协变量与分段 Cox",
            "敏感性分析排除早期事件",
        ),
        (
            "RMST difference and ratio",
            "Fine-Gray or cause-specific Cox for competing risks",
            "Time-dependent covariates and piecewise Cox",
            "Sensitivity analysis excluding early events",
        ),
        "survival_events",
        ("须定义时间起点、事件与删失规则", "非比例风险时以 RMST 作为主要补充"),
        ("Define time origin, event and censoring rules", "Use RMST as a prespecified supplement when hazards are non-proportional"),
    ),
    "prediction-model": _d(
        "prediction-model",
        "临床预测模型开发与验证",
        "Clinical prediction model development and validation",
        "预测研究",
        "Prognostic / diagnostic prediction study",
        ("TRIPOD",),
        "模型对个体风险的绝对预测概率与区分度/校准度",
        "Absolute predicted risk with discrimination and calibration",
        "主要结局的预测模型区分度（AUC/C-index）与校准度",
        "Discrimination (AUC/C-index) and calibration of the primary model",
        (
            "校准斜率与截距",
            "决策曲线净获益",
            "临床影响曲线",
            "内部验证与外部验证性能",
        ),
        (
            "Calibration slope and intercept",
            "Net benefit by decision curve analysis",
            "Clinical impact curve",
            "Internal and external validation performance",
        ),
        (
            "预设候选预测因子，按 EPV 规则控制模型复杂度",
            "logistic 或 Cox 回归构建模型，报告完整方程或 nomogram",
            "Bootstrap 内部验证并报告乐观度校正后的 AUC 与校准",
        ),
        (
            "Prespecified candidate predictors with an events-per-variable rule",
            "Logistic or Cox regression with the full equation or nomogram",
            "Bootstrap internal validation with optimism-corrected AUC and calibration",
        ),
        (
            "惩罚回归（LASSO/ridge）或随机森林对照",
            "缺失数据多重插补",
            "外部数据集验证与再校准",
            "决策曲线分析",
        ),
        (
            "Penalised regression (LASSO/ridge) or random forest comparison",
            "Multiple imputation for missing data",
            "External validation and recalibration",
            "Decision curve analysis",
        ),
        "prediction_epv",
        ("须区分开发集与验证集，避免在同一数据上评估", "报告预测因子定义、缺失处理与模型可复现信息"),
        ("Separate development and validation data; never evaluate on the development set", "Report predictor definitions, missing-data handling and reproducible model details"),
    ),
    "systematic-review": _d(
        "systematic-review",
        "系统综述（叙述性综合）",
        "Systematic review (narrative synthesis)",
        "二次研究",
        "Evidence synthesis",
        ("PRISMA", "PRISMA-P"),
        "按预设框架综合的效应方向、一致性与证据确定性",
        "Direction, consistency and certainty of evidence under a prespecified synthesis framework",
        "主要结局的方向、一致性与证据确定性",
        "Direction, consistency and certainty for the primary outcome",
        (
            "研究特征与人群差异",
            "偏倚风险与方法学质量",
            "异质性来源与亚组模式",
            "证据确定性（GRADE）",
        ),
        (
            "Study and population differences",
            "Risk of bias and methodological quality",
            "Sources of heterogeneity and subgroup patterns",
            "Certainty of evidence (GRADE)",
        ),
        (
            "按 SWiM 指南做叙述性综合，按结局分组呈现",
            "预先定义综合框架与方向性结论规则",
            "不强行合并不可比的研究",
        ),
        (
            "Narrative synthesis following the SWiM guidance, grouped by outcome",
            "Prespecified synthesis framework and rules for directional conclusions",
            "Do not pool studies that are not comparable",
        ),
        (
            "若部分研究可合并，做固定效应与随机效应对照",
            "留一法与不同偏倚风险阈值的敏感性分析",
            "按干预、人群或随访时长做亚组分析",
        ),
        (
            "Fixed-effect and random-effects comparison for the poolable subset",
            "Leave-one-out and risk-of-bias threshold sensitivity analyses",
            "Subgroup analyses by intervention, population or follow-up",
        ),
        "pooled_precision",
        ("检索、筛选与综合流程须完整可复现并附 PRISMA 流程图", "叙述性结论不得写成强于证据的疗效声明"),
        ("Document search, selection and synthesis so the review can be reproduced, with a PRISMA flow diagram", "Narrative conclusions must not claim more than the evidence supports"),
    ),
    "case-report": _d(
        "case-report",
        "病例报告",
        "Case report",
        "病例描述",
        "Case description",
        ("CARE",),
        "单个或少量病例的临床过程、诊断推理与因果线索",
        "Clinical course, diagnostic reasoning and causal clues in one or a few cases",
        "病例结局与带时间线的临床过程",
        "Case outcome and the dated clinical course",
        (
            "鉴别诊断与推理链",
            "治疗反应与安全性信号",
            "与既往文献的异同",
        ),
        (
            "Differential diagnosis and reasoning chain",
            "Treatment response and safety signals",
            "Similarities and differences from prior reports",
        ),
        (
            "按 CARE 2013 逐项描述，保留完整时间线",
            "明确诊断依据、替代解释与因果推断边界",
            "不计算组间效应量或显著性检验",
        ),
        (
            "Describe every CARE 2013 element and keep a complete timeline",
            "State the diagnostic basis, alternative explanations and limits of causal inference",
            "Do not compute between-group effects or significance tests",
        ),
        (
            "替代诊断与信息偏倚的逐条讨论",
            "与已发表病例的对照表",
            "患者视角与知情同意的补充说明",
        ),
        (
            "Item-by-item discussion of alternative diagnoses and information bias",
            "Comparison table against previously published cases",
            "Patient perspective and informed-consent statement",
        ),
        "case_report",
        ("病例报告用于提出假设，不用于推断疗效或因果", "必须取得并记录发表知情同意"),
        ("A case report generates hypotheses; it does not establish efficacy or causation", "Obtain and document informed consent for publication"),
    ),
}

DESIGN_KEYS: tuple[str, ...] = (
    "rct",
    "meta-analysis",
    "systematic-review",
    "cohort",
    "case-control",
    "cross-sectional",
    "diagnostic",
    "survival",
    "prediction-model",
    "case-report",
)


def get_design(key: str) -> Design:
    """Return the design catalogue entry, raising ``KeyError`` when unknown."""
    try:
        return DESIGNS[key]
    except KeyError as exc:
        raise KeyError(
            f"unknown design {key!r}; choose one of: {', '.join(DESIGN_KEYS)}"
        ) from exc


def get_standard(key: str) -> ReportingStandard:
    return _STANDARDS[key]


def standards_for(design: Design) -> tuple[ReportingStandard, ...]:
    return tuple(_STANDARDS[key] for key in design.standards)
