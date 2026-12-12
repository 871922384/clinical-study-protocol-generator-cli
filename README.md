# clinical-study-protocol-generator-cli

**One command, a complete clinical study protocol skeleton — for ten study designs, in Chinese or English, as Markdown, JSON or LaTeX.**

`clinical-protocol` turns a topic, a PICO/PECO sketch and a MeSH slug into a
structured protocol blueprint: eligibility placeholders, primary and secondary
endpoints, a chapter-by-chapter reporting-checklist map (CONSORT, SPIRIT,
PRISMA 2020, PRISMA-P, STROBE, STARD 2015, TRIPOD), a primary and sensitivity
statistical analysis plan, an analytic sample-size estimate, a copy-ready NLM
PubMed Boolean query, a Europe PMC query, submission milestones and canonical
links to the public MeSH × design pages.

Zero third-party runtime dependencies. Python 3.10 or newer.

> **Scope.** This is a research-teaching and protocol-writing scaffold. It
> contains placeholders and generic methods only, carries no patient-level PHI,
> and does not replace ethics/IRB review, a statistician's sign-off, or clinical
> advice. It publishes no commercial citation metrics, journal ordering or
> institutional endorsement.

---

## Why this tool

Writing a protocol from a blank page is where studies lose time and rigour.
The ten designs below cover most clinical research, yet each needs a different
reporting standard, a different estimand and a different statistical plan. This
CLI fixes the structure once, so the investigator fills in content rather than
re-inventing scaffolding.

- **Design-aware, not generic.** `rct` maps to CONSORT + SPIRIT, `meta-analysis`
  to PRISMA 2020 + PRISMA-P, `diagnostic` to STARD 2015, `prediction-model` to
  TRIPOD, and the observational designs to STROBE.
- **Queries that run.** The PubMed blocks are the exact NLM Boolean fragments
  used by the public MeSH × design matrix, so the copied query matches the site.
- **Auditable output.** JSON output is a stable `clinical-protocol/v1` document;
  Markdown and LaTeX are generated from the same structure.
- **Bilingual by design.** `--lang zh` and `--lang en` produce native output,
  not a machine translation.

## The ten designs

| Key | 中文 | English | Reporting standard | Sample-size method |
| --- | --- | --- | --- | --- |
| `rct` | 随机对照试验 | Randomised controlled trial | CONSORT 2010 + SPIRIT 2013 | two proportions / two means |
| `meta-analysis` | 系统综述与 Meta 分析 | Systematic review and meta-analysis | PRISMA 2020 + PRISMA-P | pooled precision (k studies) |
| `systematic-review` | 系统综述（叙述性综合） | Systematic review (narrative synthesis) | PRISMA 2020 + PRISMA-P | pooled precision (k studies) |
| `cohort` | 队列研究 | Cohort study | STROBE | two proportions |
| `case-control` | 病例对照研究 | Case-control study | STROBE | two proportions |
| `cross-sectional` | 横断面现况研究 | Cross-sectional study | STROBE | single proportion |
| `diagnostic` | 诊断准确性研究 | Diagnostic accuracy study | STARD 2015 | sensitivity precision |
| `survival` | 生存分析 | Survival analysis | STROBE + CONSORT | Schoenfeld events |
| `prediction-model` | 临床预测模型 | Clinical prediction model | TRIPOD | events-per-variable |
| `case-report` | 病例报告 | Case report | CARE 2013 | descriptive (no power calculation) |

## Install

```bash
python3 -m pip install .
clinical-protocol --version
```

From a checkout without installing:

```bash
PYTHONPATH=src python3 -m clinical_protocol_cli --version
```

## Commands

### `generate`

```bash
clinical-protocol generate \
  --design rct \
  --topic "Remote blood-pressure monitoring in primary care" \
  --population "Adults with treated hypertension" \
  --intervention "Home telemonitoring with pharmacist review" \
  --comparator "Usual care" \
  --outcome "Change in 24-hour systolic blood pressure at 12 months" \
  --mesh-slug d001281-atrial-fibrillation \
  --lang en --format md --out protocol.md
```

Options:

| Flag | Meaning |
| --- | --- |
| `--design` | One of the ten keys above |
| `--topic` | Working title or research question |
| `--population`, `--intervention`, `--comparator`, `--outcome` | PICO/PECO elements; empty values become a placeholder |
| `--mesh-slug` | Optional MeSH descriptor slug, e.g. `d003920-diabetes-mellitus`; enables the site deep link and derives the query term |
| `--alpha`, `--power`, `--dropout` | Planning assumptions for the analytic sample-size estimate |
| `--lang` | `zh` (default) or `en` |
| `--format` | `md` (default), `json` or `tex` |
| `--out` | Write to a file instead of stdout; parent directories are created |

### `designs`

```bash
clinical-protocol designs --lang en --format md
clinical-protocol designs --format json
```

Lists the ten designs with their reporting standards and core statistical
methods. Supports the same `--lang`, `--format` and `--out` flags.

### `pubmed-query`

```bash
clinical-protocol pubmed-query --design diagnostic --term "Heart Failure"
clinical-protocol pubmed-query --design cohort --mesh-slug d003920-diabetes-mellitus --format json
```

Prints the exact PubMed Boolean query, its encoded search URL, the Europe PMC
equivalent and, when a slug is supplied, the canonical MeSH × design page.

## What the output contains

1. Protocol snapshot: design, family, reporting standard, estimand, language.
2. PICO / PECO / PIRT rows, mapped to the design.
3. Eligibility inclusion and exclusion placeholders.
4. Primary endpoint plus design-specific secondary endpoints.
5. A chapter-by-chapter checklist for every applicable reporting standard.
6. Primary and sensitivity statistical analysis plans.
7. An analytic sample-size estimate with its parameters.
8. Copy-ready PubMed and Europe PMC queries.
9. Submission timeline milestones.
10. Canonical links to `https://jikeyan.cn/checklists/` and the MeSH × design page.

## Output formats

- **Markdown** — readable protocol draft for a shared document.
- **JSON** — `clinical-protocol/v1`, stable keys, safe for downstream tooling.
- **LaTeX** — a compilable `article` skeleton with escaped special characters.

All three are generated from one `ProtocolPlan`, so they never drift apart.

## Sample-size methods

The CLI ships closed-form planning helpers with no third-party dependency:

| Method | Formula |
| --- | --- |
| `two_proportions` | Normal-approximation two-proportion comparison, optional allocation ratio and dropout |
| `two_means` | Two-mean comparison via standardised difference |
| `single_proportion` | Prevalence estimate within a margin of error |
| `diagnostic_accuracy` | Sensitivity estimate within a margin of error |
| `survival_events` | Schoenfeld events formula, inflated by the expected event rate |
| `prediction_epv` | Events-per-variable rule for prediction models |
| `pooled_precision` | Expected confidence-interval half-width for *k* pooled studies |

Every estimate is labelled as a scaffold. A statistician must confirm the final
sample size against the primary endpoint, design effect and multiplicity.

## Library use

```python
from clinical_protocol_cli import build_plan, render

plan = build_plan(
    "prediction-model",
    "ICU readmission",
    "Adult ICU survivors",
    "Candidate predictors",
    "Usual care",
    "30-day unplanned readmission",
    lang="en",
    mesh_slug="d001281-atrial-fibrillation",
)
print(render(plan, "json"))
print(plan.queries.pubmed_query)
print(plan.sample_size.value)
```

## Tests and CI

```bash
python3 -m unittest discover -s tests -v
```

The suite covers all ten designs × two languages × three formats, query
syntax and URL encoding, slug validation, sample-size edge cases, CLI exit
codes, file output, and a repository-wide compliance scan for prohibited
claims. CI runs Python 3.10–3.13 and builds a wheel.

## Ecosystem

Part of a small open clinical-research ecosystem:

- [`jikeyan-research-mcp`](https://github.com/871922384/jikeyan-research-mcp) — no-auth MCP tools.
- [`jikeyan-open-api-sdk`](https://github.com/871922384/jikeyan-open-api-sdk) — Python and Node clients for the public REST API.
- [`clinical-biostatistics-and-reporting-checklists`](https://github.com/871922384/clinical-biostatistics-and-reporting-checklists) — the full checklist library.
- Live checklists: <https://jikeyan.cn/checklists/>
- MeSH × design matrix: <https://global.jikeyan.cn/en/mesh/>

## Compliance boundaries

- Public metadata and synthetic examples only; no patient-level records, no PHI.
- No commercial citation metrics, journal partitions or rankings.
- No paywall circumvention.
- No institutional endorsement or medical advice.
- The output is a scaffold, never a finished protocol or an ethics submission.

## 中文摘要

`clinical-study-protocol-generator-cli` 是零依赖的临床研究方案生成 CLI。输入研究设计、主题与 PICO/PECO 要素，即可生成结构化方案骨架：纳排标准占位、主要与次要终点、逐章报告规范核对清单（CONSORT / SPIRIT / PRISMA 2020 / PRISMA-P / STROBE / STARD 2015 / TRIPOD）、主分析与敏感性分析计划、解析样本量估算、可直接复制的 PubMed 布尔检索式与 Europe PMC 检索式、投稿时间线，以及 `jikeyan.cn/checklists/` 与 MeSH × 设计页直链。

- 覆盖 10 种设计：`rct`、`meta-analysis`、`systematic-review`、`cohort`、`case-control`、`cross-sectional`、`diagnostic`、`survival`、`prediction-model`、`case-report`。
- 三种输出：Markdown、JSON（`clinical-protocol/v1`）与 LaTeX；中英双语 `--lang zh|en`。
- 三种命令：`generate`、`designs`、`pubmed-query`，均支持 `--out` 写文件。
- 仅作科研教学与方案撰写脚手架，不含患者级 PHI，不替代伦理/IRB 审查、统计师复核或临床诊疗建议；不发布商业引文指标，不宣称机构背书。

```bash
python3 -m pip install .
clinical-protocol generate --design cohort --topic "夜班与心血管风险" \
  --population "成年护士" --intervention "夜班暴露" --comparator "白班" \
  --outcome "主要心血管事件" --mesh-slug d003920-diabetes-mellitus --lang zh
```

## License

MIT. See [LICENSE](LICENSE).
