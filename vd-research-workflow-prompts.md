# vd-research · Workflow Prompts | 工作流提示词

This file stores project-level invocation prompts without restating the full methods already fixed in the skills. It borrows the skills' austere documentation voice and causal layout; task objects, execution order, checks, and reporting fields come from the repository's real workflow. No step exists merely to imitate a style.
本文件收纳项目内的调用提示，不系统复述 skill 已固定的方法。它借用 skill 文档的克制语言与逻辑链排版；任务对象、执行顺序、核验项与汇报字段均来自本项目的真实工作流，不为贴合文风增加无关步骤。

## Operating contract | 使用契约

| Field · 字段 | Contract · 约定 |
|---|---|
| Order · 顺序 | **A ingest → B synthesis and essay → C article header image.** Groups A and B each contain production, execution check, and independent audit. Group C generates and inspects in one pass.<br>**A 入库 → B 综合与文稿 → C 文章头图。**A、B 各含制作、执行检验与独立审计；C 在同一轮完成生成与视觉验收。 |
| Independence · 独立性 | Run A3 and B3 in a fresh task over saved artifacts when possible. Otherwise rebuild the acceptance ledger or daily view from files; do not inherit a prior conversational verdict.<br>A3、B3 优先在新任务中直接读取已落盘工件；否则须从文件重新建立验收清单或当日判断，不得沿用前两轮的口头结论。 |
| Variables · 变量 | English prompts use `{date}`; Chinese prompts use `{日期}`; both use the eight-digit `{YYYYMMDD}`.<br>英文提示使用 `{date}`，中文提示使用 `{日期}`；两者均使用八位日期 `{YYYYMMDD}`。 |
| Language · 语言 | Expand and run one language block per task. Never send the English and Chinese versions together.<br>每次任务只展开并运行一种语言的代码块；不要同时发送英文与中文版本。 |

---

## A. Report ingest | 研报入库

Applicable skill: `vd-report-ingest`. · 适用 skill：`vd-report-ingest`。

Logic chain: **close the daily source set → extract by page or transcribe by vision → retranslate bilingually with page markers → summarize each report → refresh the index → reconcile 1:1:1 → audit independently by vision → repair and report.**
逻辑链：**闭合当日原件 → 分页提取或视觉转写 → 双语重译并保留页标 → 逐篇摘要 → 刷新索引 → 核对 1:1:1 → 独立视觉复核 → 修复并对账。**

1:1:1 means three artifacts share one full-title slug and map strictly:
1:1:1 指同一完整标题 slug 下的三件工件严格对应：

`source-pdfs/<file>` → `bilingual-transcripts/<slug>-Bilingual.md` → `report-summaries/<slug>-Summary.md`

| Pass · 轮次 | Role · 职责 |
|---|---|
| **A1** | Build the artifact chain: complete the traceable bilingual transcript before deriving the summary.<br>建立工件链：先完成可追溯双语稿，再从双语稿生成摘要。 |
| **A2** | Check content alignment: compare the source and both downstream artifacts page by page; repair from the earliest failing stage.<br>检查内容对齐：逐页比较原件与两个下游工件，缺失即从上游修复。 |
| **A3** | Perform independent visual acceptance: distrust prior completion status, re-view every source, and decide each three-artifact row.<br>独立视觉验收：不采信既有完成状态，重新查看原件并对三类工件作最终判定。 |

### A1. Production | 制作

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Read in full and strictly follow `SKILL.md`, `logic.md`, and `style.md` under
`portable-agent-skills/vd-report-ingest`. Process every source newly added on {date}
under `source-pdfs`, including PDFs, scans, JPGs, PNGs, and other supported formats.

First close the daily intake set and preserve the full-title slug. Read every page.
Extract reliable text page by page first; use the model's own vision to transcribe
scanned pages, images, charts, and content that cannot be extracted reliably. Then
complete the page-marked `bilingual-transcripts/<slug>-Bilingual.md`, with the agent
retranslating against the source. Only after the bilingual body is complete, write
`report-summaries/<slug>-Summary.md`, then refresh
`synthesis/all-reports-index.md`. Do not substitute third-party OCR, free machine
translation, direct source-to-summary writing, or file-existence checks for these stages.

Ensure each `source-pdfs/<file>`, its
`bilingual-transcripts/<slug>-Bilingual.md`, and its
`report-summaries/<slug>-Summary.md` form a strict 1:1:1 row. Every summary claim
must map to a specific transcript page and include a checkable conclusion and a
falsifier. Write and repair the artifacts directly; report counts, all three path
types, low-confidence items, and unresolved issues.
```

#### 中文

```text
请完整读取并严格执行 `portable-agent-skills/vd-report-ingest` 中的 `SKILL.md`、
`logic.md` 与 `style.md`，处理 {日期} 新增的全部 `source-pdfs` 原件，包括 PDF、扫描件、
JPG、PNG 与其他受支持格式。

先闭合当日输入集并保留完整标题 slug。逐页读取全部内容：可提取文本先分页提取；扫描页、
图片、图表及无法可靠提取的内容使用模型自身的视觉能力转写。随后完成带页标的
`bilingual-transcripts/<slug>-Bilingual.md`，由 agent 对照原文完成双语重译；双语正文完整后，
再生成 `report-summaries/<slug>-Summary.md`，最后刷新 `synthesis/all-reports-index.md`。
不得以第三方 OCR、免费机翻、摘要直读原件或文件存在性检查替代上述步骤。

确保每份 `source-pdfs/<file>`、对应的 `bilingual-transcripts/<slug>-Bilingual.md` 与
`report-summaries/<slug>-Summary.md` 形成 1:1:1。摘要主张须回指双语稿具体页，并包含可检验
结论与证伪条件。直接写入并修复工件；完成后汇报数量、三类路径、低置信项与未解决问题。
```

</details>

### A2. Content-alignment check | 内容对齐检验

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Re-check every source dated {date} under `source-pdfs` and all corresponding
generated artifacts. Do not stop at confirming that files exist.

For each source, list and verify this row first:
`source-pdfs/<file>` ↔ `bilingual-transcripts/<slug>-Bilingual.md` ↔
`report-summaries/<slug>-Summary.md`.

Use the model's own vision to reread every page of every PDF and scan, and every
image; cross-check the visual reading against extractable text. Confirm that source
page count matches transcript page markers; body text, tables, captions, chart
figures, units, qualifications, negation, and causal direction all enter the
corresponding EN/ZH blocks; and no block, page, figure, translation, or wording is
missing or wrong. Then confirm that the summary front matter `source` points to
that transcript and every load-bearing fact, number, stance, mechanism, and
falsifier maps to a specific page marker.

If the full-title slug, page count, markers, bilingual blocks, metadata, or content
mapping is wrong, repair the earliest failing stage and rerun every affected
downstream stage. Finally, report alignment, actual repairs, and remaining
low-confidence items for every row, with all three paths shown.
```

#### 中文

```text
请重新检查 {日期} 的全部 `source-pdfs` 原件及对应生成内容，不要只核对文件是否存在。

对每份原件先列出并核验：
`source-pdfs/<file>` ↔ `bilingual-transcripts/<slug>-Bilingual.md` ↔
`report-summaries/<slug>-Summary.md`。

使用模型自身的视觉能力逐页重新读取每份 PDF、扫描件和图片，并与可提取文本交叉检查。
核对原件页数与双语稿页标是否一致；正文、表格、图注、图中数字、单位、限定词、否定关系和
因果方向是否完整进入对应 EN/ZH 块；是否存在空块、漏页、漏图、漏译或错译。再核对摘要
front matter 的 `source` 是否指向该双语稿，且每条承重事实、数字、立场、机制和证伪条件均能
回指具体页标。

发现完整标题 slug、页数、页标、双语块、元数据或内容映射错位时，从最上游缺陷处直接修复，
并重跑受影响的下游步骤。最后按三类路径逐件汇报对齐结果、实际修复与仍需降置信处理之处。
```

</details>

### A3. Independent visual acceptance | 独立视觉验收

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Perform a final independent acceptance pass on the report-ingest results for
{date}. Do not inherit the prior "complete" verdict, reread only extracted text,
or merely count files. Use the model's own vision to view every page of every PDF
and every image again.

Use one row as the acceptance unit:
`source-pdfs/<file>` ↔ `bilingual-transcripts/<slug>-Bilingual.md` ↔
`report-summaries/<slug>-Summary.md`.

Confirm that all three artifacts share one full-title slug with no missing,
duplicate, or crossed artifact; source page count maps completely to
`<!-- PDF Page N -->`; the transcript is page-complete, bilingual, accurate, and
has no empty blocks; the summary `source` points to that transcript; its
load-bearing content maps to page markers; and it complies with
`vd-report-ingest`. Recheck charts, numbers, dates, units, proper nouns,
comparisons, negation, certainty, and causal direction closely.

Repair every problem directly and repeat acceptance. For each source, report all
three complete paths, page/image count, visual-review status, transcript status,
summary status, 1:1:1 status, repaired problems, and unresolved issues. Report
overall completion only after every row passes.
```

#### 中文

```text
请对 {日期} 的 report ingest 结果做最终独立验收。不要沿用前一次“已完成”的判断，也不要
仅复读提取文本或统计文件数量；使用模型自身的视觉能力重新查看每份 PDF 的每一页及每张图片。

逐件以这一行作为验收单元：
`source-pdfs/<file>` ↔ `bilingual-transcripts/<slug>-Bilingual.md` ↔
`report-summaries/<slug>-Summary.md`。

确认三者使用同一完整标题 slug 且无缺件、重复或串件；原件页数与 `<!-- PDF Page N -->` 完整
对应；双语稿逐页、双语、准确且无空块；摘要的 `source` 指向该双语稿，承重内容可回指页码，
并符合 `vd-report-ingest`。重点复核图表、数字、时间、单位、专名、比较、否定、确定程度与
因果方向。

发现问题后直接修复并重新验收。最终按原件列出三类完整路径、页数/图片数、视觉复核状态、
双语稿状态、摘要状态、1:1:1 状态、已修复问题及未解决问题。只有每一行通过后才能汇报整体完成。
```

</details>

## B. Synthesis + public essay | 综合研判与文稿

Applicable skills: `vd-synthesis-refresh`, `vd-essay-distill`. · 适用 skill：`vd-synthesis-refresh`、`vd-essay-distill`。

Logic chain: **close the daily corpus → check source text → verify publicly → produce synthesis and essay → read complete history → check today's essay → rebuild a daily-only view → reintroduce history as thought points → audit bias and polish the essay.**
逻辑链：**闭合当日材料 → 回查原文 → 公开核验 → 生成 synthesis 与文稿 → 全量阅读历史 → 检查当日文稿 → 重建仅基于当日的判断 → 把历史作为思考点重新引入 → 审计偏差并润色文稿。**

| Pass · 轮次 | Role · 职责 |
|---|---|
| **B1** | Form the judgment: produce the synthesis and public essay; daily evidence sets direction.<br>建立判断：生成 synthesis 与 public-essay；由当日证据决定方向。 |
| **B2** | Check the essay: read complete history, then check and polish only today's public essay for skill execution, daily primacy, and earned extension.<br>检查文稿：全量阅读历史后，只检查并润色当日 public-essay，核验 skill 执行、当日主体与有效延伸。 |
| **B3** | Audit essay bias: rebuild a daily-only view first, then use complete history to test rather than govern today's public essay.<br>审计文稿偏差：先重建仅基于当日的判断，再以全量历史检验而非支配当日 public-essay。 |

### B1. Production | 制作

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Read in full and strictly follow each `SKILL.md`, `logic.md`, and `style.md` under
`portable-agent-skills/vd-synthesis-refresh` and
`portable-agent-skills/vd-essay-distill`. Produce the synthesis and public essay
for {date}.

Use every daily `report-summaries` file as the primary corpus. Selectively check
the daily files under `bilingual-transcripts` that support load-bearing claims,
and verify key facts and numbers against public information. Selectively read
relevant prior syntheses and public essays to place today's judgment in the
continuing research view; use historical public essays to calibrate voice,
density, rhythm, progression, paragraphing, and heading hierarchy. Historical
material must not replace daily evidence or pre-set today's direction.

Produce:
- `synthesis/rolling-window-{YYYYMMDD}-{YYYYMMDD}.md`
- `public-essays/{YYYYMMDD}_<short-topic>.md`

Keep the synthesis concise: retain only decision-bearing numbers and compare
briefly with the prior window. Build the public essay mainly from today's facts
and insights. Prior content may enter only for cross-validation, support,
falsification, or a necessary extension that forms a material link. Inherit the
historical writing method and judgment discipline, not old conclusions; do not
copy old titles, structures, or sentences. Let evidence decide improvement,
deterioration, or divergence; do not force equal positive and negative weight.
Bold only load-bearing judgments, and do not omit emphasis where it is earned.

Write both files directly. Run each skill's self-check over sources, timestamps,
sample count, probabilities, paths, and Markdown structure.
```

#### 中文

```text
请完整读取并严格执行 `portable-agent-skills/vd-synthesis-refresh` 与
`portable-agent-skills/vd-essay-distill` 中各自的 `SKILL.md`、`logic.md` 与 `style.md`，
制作 {日期} 的 synthesis 与 public-essay。

以当日全部 `report-summaries` 为主体；选择性回查 `bilingual-transcripts` 中与承重主张对应的
当日文件，并以公开信息核验关键事实与数字。选择性阅读前期相关 synthesis 与 public-essays，
把当日判断纳入连续研判；同时从历史 public-essays 校准语气、密度、节奏、递进、分段与大小
标题逻辑。历史材料不得替代当日证据或预设今日方向。

生成：
- `synthesis/rolling-window-{YYYYMMDD}-{YYYYMMDD}.md`
- `public-essays/{YYYYMMDD}_<short-topic>.md`

synthesis 只保留推动判断的关键数据，并与前一窗口简要对照。public-essay 以当日事实和当日
洞见为主；前期内容只用于交叉验证、支撑、证伪和形成关键联系时的必要延伸。继承历史文章的
写法与判断纪律，不继承旧结论，也不复制旧标题、结构或句式。由证据判断改善、恶化或分化，
不强求正反各半。只加粗承重判断；该加粗的不得遗漏。

直接写入两个文件，并按各 skill 的自检清单校验来源、时间戳、样本数、概率、路径与 Markdown。
```

</details>

### B2. Execution check | 执行检验

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Check and, where needed, polish only today's
`public-essays/{YYYYMMDD}_<short-topic>.md` against `vd-essay-distill`. Do not
modify the synthesis in this pass, and do not merely confirm compliance in prose.

Read in full every file from the earliest record through the current day under
`public-essays`, `synthesis`, and `report-summaries`. Selectively check the
`bilingual-transcripts` files relevant
to the essay's load-bearing claims, and use public information to verify facts,
reasoning, and any new insight. History may supply thought points, support,
falsification, extension, and a style reference; it must not displace today's
content or import an old conclusion.

Confirm that the essay remains mainly about today's content, follows the skill's
logic, preserves the established voice, density, rhythm, paragraphing, and
heading hierarchy without copying old titles, structures, or sentences, and
bolds every earned load-bearing line without decorative emphasis. Apply the same
proof standard to improvement and deterioration. Repair the essay directly,
then recheck its sources, `generated_at`, length, formatting, and close.
```

#### 中文

```text
请只检查并按需润色当日 `public-essays/{YYYYMMDD}_<short-topic>.md`，严格对照
`vd-essay-distill`；本轮不修改 synthesis，也不要只做口头确认。

逐篇全文阅读 `public-essays`、`synthesis` 与 `report-summaries` 中从最早记录到当日的全部
文件。选择性回查与文稿承重主张相关的 `bilingual-transcripts`，并用公开信息核验事实、推理
与新增洞见。历史
内容只用于提供思考点、支撑、证伪、必要延伸和风格参照，不得取代当日内容或带入旧结论。

确认文稿仍主要讲当日内容，遵循 skill 的逻辑，并保持既有语气、密度、节奏、分段与标题层级，
但不复制旧标题、结构或句式。该加粗的承重句不得遗漏，也不得用加粗制造情绪；改善与恶化使用
同一证明标准。发现问题后直接润色文稿，再检查来源、`generated_at`、篇幅、格式与收束。
```

</details>

### B3. Independent audit | 独立审计

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Perform a final independent bias audit of only today's
`public-essays/{YYYYMMDD}_<short-topic>.md`. Do not modify the synthesis or inherit
the conversational verdict from the first two passes.

First use every current-day `report-summaries` file, selectively relevant
`bilingual-transcripts`, and public information to record a provisional view that
does not cite history: positive evidence, negative evidence, unresolved evidence,
and the net direction versus the prior window. Only then read in full every
historical file under `public-essays`, `synthesis`, and `report-summaries`, and
selectively return to the relevant transcripts. Use history only as thought
points for cross-validation, support, falsification, and extension.

Audit historical anchoring, asymmetric standards for positive and negative
evidence, duplicate counting, and any mismatch between today's evidence and the
essay's title, tone, section endings, or conclusion. Do not force neutrality; use
one proof standard. If history changes the provisional view, identify the evidence
that earned the change. Keep today's content primary, verify load-bearing claims
against public information, and directly polish only the public essay. Finally
recheck bolding, heading hierarchy, sources, `generated_at`, length, and the close.
```

#### 中文

```text
请只对当日 `public-essays/{YYYYMMDD}_<short-topic>.md` 做最终独立偏差审计。本轮不修改
synthesis，也不得沿用前两轮的口头结论。

先仅用当日全部 `report-summaries`、选择性相关的 `bilingual-transcripts` 与公开信息，记录一份
不引用历史的临时判断：积极证据、消极证据、未定证据及相对前一窗口的净方向。然后逐篇全文
阅读历史 `public-essays`、`synthesis` 与 `report-summaries` 中的全部文件，并选择性回查相关
双语稿。历史只作为交叉验证、支撑、证伪和延伸的思考点。

审计历史锚定、正负证据标准不对称、同一事件重复计数，以及当日证据与标题、语气、段尾或
结论的方向错配。不强求中立；使用同一证明标准。若历史改变临时判断，须指出是哪组证据赢得了
改变。保持当日内容为主体，以公开信息复核承重主张，并只直接润色 public-essay。最后检查
加粗、标题层级、来源、`generated_at`、篇幅与收束。
```

</details>

## C. Public-essay header image | 文稿头图

Logic chain: **read today's essay → distill its central tension → translate it into an abstract visual metaphor → generate a 21:9 header → save → inspect and repair → report.**
逻辑链：**读取当日文稿 → 提炼主题张力 → 转为抽象视觉隐喻 → 生成 21:9 头图 → 保存 → 检查并修复 → 汇报。**

### C1. Generate and inspect | 生成与验收

<details>
<summary><strong>Prompt variants · 提示词版本</strong></summary>

#### English

```text
Use the available image-generation capability. Read in full today's latest
`public-essays/{YYYYMMDD}_*.md`, generate one article header image from its core
theme and judgment, and save it as
`figures/{YYYYMMDD}_<short-topic>-header.png`. If more than one essay exists for
the day, select the one with the latest `generated_at` and name its path in the
report. Do not restate the article literally; translate its theme into an
abstract, recognizable but indirect visual metaphor.

Format: an ultrawide 21:9 landscape suitable for a public-account or article header.

Mood: austere, restrained retrofuturism — rational, distant, quiet, sparse, and
rich in negative space, like an allegorical illustration held in a future
archive. The image should feel like a calm observation of technological
civilization, with slight philosophical pressure and a sense of order. Avoid
commercial-poster aesthetics, spectacle, bustle, and neon cyberpunk.

Content boundary: express the theme only in abstraction. Show no specific
company, product, logo, real person, readable text, number, or chart.

Visual requirements: low saturation; restrained warm-cool balance; precise but
uncluttered detail; a sense of research, philosophy, and civilizational scale.

Inspect the actual generated image. If composition, negative space, aspect ratio,
or content boundaries fail, repair or regenerate it. Finally report the complete
file path, pixel dimensions, actual aspect ratio and its deviation from 21:9, and
confirm whether any readable text, logo, brand symbol, real person, or other
prohibited element remains.
```

#### 中文

```text
请使用可用的图像生成能力，完整读取今日最新的 `public-essays/{YYYYMMDD}_*.md`，基于文章的
核心主题和判断生成一张文章头图，并保存为 `figures/{YYYYMMDD}_<short-topic>-header.png`。
若当日有多篇，以 `generated_at` 最新者为准，并在汇报中点名源文路径。不要直接复述文章；
把主题转译为一个抽象、可辨认但不直白的视觉隐喻。

规格：21:9 横版超宽比例，适合作为公众号或文章头图。

画面基调：冷峻克制的复古未来主义；理性、疏离、安静、稀疏且有留白，像未来档案馆中的寓言
式插画。画面应带有技术文明被冷静观察的感觉，以及轻微的哲学性压迫感和秩序感。避免商业
海报感、炫技、热闹和霓虹赛博朋克。

内容边界：只做抽象表达；不得出现具体公司、产品、Logo、现实人物、可读文字、数字或图表。

视觉要求：低饱和配色，冷暖克制；细节精确但不拥挤；保持研究感、哲学感与文明尺度。

生成后查看实际图片。若构图、留白、比例或内容边界不合格，直接修复或重新生成。最后汇报完整
文件路径、像素尺寸、实际宽高比及其与 21:9 的偏差，并确认是否存在可读文字、Logo、品牌符号、
现实人物或其他不应出现的元素。
```

</details>
