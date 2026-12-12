"""Analytic sample-size helpers used by the protocol scaffold.

Every function is a closed-form planning calculation with no third-party
dependency. The numbers are illustrative planning estimates for the protocol
skeleton, not a substitute for a statistician's final calculation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import NormalDist

_NORMAL = NormalDist()


@dataclass(frozen=True)
class SampleSizeResult:
    method: str
    label_zh: str
    label_en: str
    value: int
    detail_zh: str
    detail_en: str

    def as_dict(self) -> dict[str, object]:
        return {
            "method": self.method,
            "label_zh": self.label_zh,
            "label_en": self.label_en,
            "value": self.value,
            "detail_zh": self.detail_zh,
            "detail_en": self.detail_en,
        }


def _z(alpha: float, two_sided: bool = True) -> float:
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be between 0 and 1")
    return _NORMAL.inv_cdf(1 - alpha / 2 if two_sided else 1 - alpha)


def _z_power(power: float) -> float:
    if not 0.5 <= power < 1.0:
        raise ValueError("power must be in [0.5, 1)")
    return _NORMAL.inv_cdf(power)


def two_proportions(
    p1: float,
    p2: float,
    alpha: float = 0.05,
    power: float = 0.8,
    ratio: float = 1.0,
    dropout: float = 0.0,
) -> SampleSizeResult:
    """Per-group sample size for a two-proportion comparison."""
    for name, value in (("p1", p1), ("p2", p2)):
        if not 0.0 < value < 1.0:
            raise ValueError(f"{name} must be between 0 and 1")
    if math.isclose(p1, p2):
        raise ValueError("p1 and p2 must differ")
    if ratio <= 0:
        raise ValueError("ratio must be positive")
    if not 0.0 <= dropout < 1.0:
        raise ValueError("dropout must be in [0, 1)")
    pbar = (p1 + ratio * p2) / (1 + ratio)
    za, zb = _z(alpha), _z_power(power)
    numerator = (
        za * math.sqrt((1 + 1 / ratio) * pbar * (1 - pbar))
        + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2) / ratio)
    ) ** 2
    n1 = math.ceil(numerator / (p1 - p2) ** 2)
    n2 = math.ceil(n1 * ratio)
    inflated = math.ceil(n1 / (1 - dropout)) if dropout else n1
    return SampleSizeResult(
        method="two_proportions",
        label_zh="两样本率比较（每组）",
        label_en="Two-proportion comparison (per group)",
        value=inflated,
        detail_zh=(
            f"p1={p1:.3f}, p2={p2:.3f}, α={alpha}, 把握度={power}, "
            f"分配比={ratio:g}, 脱落率={dropout:.0%} → 每组约 {inflated} 例"
        ),
        detail_en=(
            f"p1={p1:.3f}, p2={p2:.3f}, alpha={alpha}, power={power}, "
            f"allocation ratio={ratio:g}, dropout={dropout:.0%} -> about {inflated} per group"
        ),
    )


def two_means(
    delta: float,
    sd: float,
    alpha: float = 0.05,
    power: float = 0.8,
    ratio: float = 1.0,
    dropout: float = 0.0,
) -> SampleSizeResult:
    """Per-group sample size for a two-mean comparison."""
    if delta <= 0 or sd <= 0:
        raise ValueError("delta and sd must be positive")
    if ratio <= 0:
        raise ValueError("ratio must be positive")
    if not 0.0 <= dropout < 1.0:
        raise ValueError("dropout must be in [0, 1)")
    za, zb = _z(alpha), _z_power(power)
    n1 = math.ceil(2 * (za + zb) ** 2 * (sd / delta) ** 2)
    if ratio != 1.0:
        n1 = math.ceil((1 + 1 / ratio) * (za + zb) ** 2 * (sd / delta) ** 2)
    inflated = math.ceil(n1 / (1 - dropout)) if dropout else n1
    return SampleSizeResult(
        method="two_means",
        label_zh="两样本均数比较（每组）",
        label_en="Two-mean comparison (per group)",
        value=inflated,
        detail_zh=(
            f"Δ={delta:g}, SD={sd:g}, α={alpha}, 把握度={power}, "
            f"脱落率={dropout:.0%} → 每组约 {inflated} 例"
        ),
        detail_en=(
            f"delta={delta:g}, SD={sd:g}, alpha={alpha}, power={power}, "
            f"dropout={dropout:.0%} -> about {inflated} per group"
        ),
    )


def single_proportion(
    prevalence: float,
    margin: float = 0.05,
    alpha: float = 0.05,
) -> SampleSizeResult:
    """Sample size for estimating a prevalence within a margin of error."""
    if not 0.0 < prevalence < 1.0:
        raise ValueError("prevalence must be between 0 and 1")
    if not 0.0 < margin < 1.0:
        raise ValueError("margin must be between 0 and 1")
    n = math.ceil(_z(alpha) ** 2 * prevalence * (1 - prevalence) / margin**2)
    return SampleSizeResult(
        method="single_proportion",
        label_zh="单样本患病率估计",
        label_en="Single-proportion prevalence estimate",
        value=n,
        detail_zh=f"预期患病率={prevalence:.1%}, 允许误差=±{margin:.1%}, α={alpha} → 约 {n} 例",
        detail_en=f"expected prevalence={prevalence:.1%}, margin=+/-{margin:.1%}, alpha={alpha} -> about {n}",
    )


def diagnostic_accuracy(
    sensitivity: float = 0.9,
    margin: float = 0.05,
    alpha: float = 0.05,
) -> SampleSizeResult:
    """Sample size for estimating sensitivity within a margin of error."""
    if not 0.0 < sensitivity < 1.0:
        raise ValueError("sensitivity must be between 0 and 1")
    if not 0.0 < margin < 1.0:
        raise ValueError("margin must be between 0 and 1")
    n = math.ceil(_z(alpha) ** 2 * sensitivity * (1 - sensitivity) / margin**2)
    return SampleSizeResult(
        method="diagnostic_accuracy",
        label_zh="诊断敏感度估计",
        label_en="Diagnostic sensitivity estimate",
        value=n,
        detail_zh=f"预期敏感度={sensitivity:.1%}, 允许误差=±{margin:.1%}, α={alpha} → 约 {n} 例阳性",
        detail_en=f"expected sensitivity={sensitivity:.1%}, margin=+/-{margin:.1%}, alpha={alpha} -> about {n} positive cases",
    )


def survival_events(
    hr: float,
    alpha: float = 0.05,
    power: float = 0.8,
    allocation: float = 0.5,
    event_rate: float = 0.5,
) -> SampleSizeResult:
    """Total sample size from Schoenfeld's events formula."""
    if hr <= 0 or math.isclose(hr, 1.0):
        raise ValueError("hr must be positive and different from 1")
    if not 0.0 < allocation < 1.0:
        raise ValueError("allocation must be in (0, 1)")
    if not 0.0 < event_rate <= 1.0:
        raise ValueError("event_rate must be in (0, 1]")
    za, zb = _z(alpha), _z_power(power)
    events = math.ceil((za + zb) ** 2 / (math.log(hr) ** 2 * allocation * (1 - allocation)))
    total = math.ceil(events / event_rate)
    return SampleSizeResult(
        method="survival_events",
        label_zh="生存终点（Schoenfeld 事件数）",
        label_en="Time-to-event endpoint (Schoenfeld events)",
        value=total,
        detail_zh=(
            f"HR={hr:g}, α={alpha}, 把握度={power}, 事件率={event_rate:.0%} "
            f"→ 需 {events} 个事件，约 {total} 例"
        ),
        detail_en=(
            f"HR={hr:g}, alpha={alpha}, power={power}, event rate={event_rate:.0%} "
            f"-> {events} events, about {total} participants"
        ),
    )


def prediction_epv(
    predictors: int = 10,
    prevalence: float = 0.2,
    epv: int = 10,
) -> SampleSizeResult:
    """Sample size from the events-per-variable rule for prediction models."""
    if predictors < 1:
        raise ValueError("predictors must be at least 1")
    if not 0.0 < prevalence < 1.0:
        raise ValueError("prevalence must be between 0 and 1")
    if epv < 1:
        raise ValueError("epv must be at least 1")
    events = predictors * epv
    n = math.ceil(events / prevalence)
    return SampleSizeResult(
        method="prediction_epv",
        label_zh="预测模型（EPV 规则）",
        label_en="Prediction model (events-per-variable rule)",
        value=n,
        detail_zh=(
            f"{predictors} 个候选预测因子 × EPV={epv} = {events} 个事件，"
            f"结局发生率={prevalence:.0%} → 约 {n} 例"
        ),
        detail_en=(
            f"{predictors} candidate predictors x EPV={epv} = {events} events, "
            f"outcome prevalence={prevalence:.0%} -> about {n} participants"
        ),
    )


def pooled_precision(
    k: int = 10,
    tau: float = 0.2,
    alpha: float = 0.05,
) -> SampleSizeResult:
    """Expected half-width of a pooled estimate given the number of studies."""
    if k < 2:
        raise ValueError("k must be at least 2 studies")
    if tau <= 0:
        raise ValueError("tau must be positive")
    half_width = _z(alpha) * tau / math.sqrt(k)
    return SampleSizeResult(
        method="pooled_precision",
        label_zh="Meta 分析合并精度（研究数）",
        label_en="Pooled precision (number of studies)",
        value=k,
        detail_zh=(
            f"k={k} 项研究、τ={tau:g} → 合并效应 95% CI 半宽约 ±{half_width:.3f}；"
            "漏斗图与 Egger 检验通常建议 k≥10"
        ),
        detail_en=(
            f"k={k} studies, tau={tau:g} -> pooled 95% CI half-width about +/-{half_width:.3f}; "
            "funnel plots and Egger's test usually need k>=10"
        ),
    )


def case_report(cases: int = 1) -> SampleSizeResult:
    """Descriptive case count; a case report has no formal power calculation."""
    if cases < 1:
        raise ValueError("cases must be at least 1")
    return SampleSizeResult(
        method="case_report",
        label_zh="病例报告（描述性，无样本量计算）",
        label_en="Case report (descriptive, no sample-size calculation)",
        value=cases,
        detail_zh=(
            f"本设计拟报告 {cases} 例；病例报告不做把握度计算，"
            "重点在完整时间线、诊断推理与知情同意"
        ),
        detail_en=(
            f"Planned descriptive report of {cases} case(s); no power calculation applies. "
            "Focus on the complete timeline, diagnostic reasoning and informed consent."
        ),
    )


def estimate(
    method: str,
    *,
    alpha: float = 0.05,
    power: float = 0.8,
    dropout: float = 0.0,
) -> SampleSizeResult:
    """Return the default planning estimate for a design's method."""
    defaults = {
        "two_proportions": lambda: two_proportions(0.30, 0.45, alpha, power, 1.0, dropout),
        "two_means": lambda: two_means(0.5, 1.0, alpha, power, 1.0, dropout),
        "single_proportion": lambda: single_proportion(0.20, 0.05, alpha),
        "diagnostic_accuracy": lambda: diagnostic_accuracy(0.90, 0.05, alpha),
        "survival_events": lambda: survival_events(0.70, alpha, power, 0.5, 0.50),
        "prediction_epv": lambda: prediction_epv(10, 0.20, 10),
        "pooled_precision": lambda: pooled_precision(10, 0.20, alpha),
        "case_report": lambda: case_report(1),
    }
    try:
        factory = defaults[method]
    except KeyError as exc:
        raise ValueError(f"unknown sample-size method {method!r}") from exc
    return factory()
