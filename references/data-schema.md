# Question data format

`questions.json` is the private build input. The builder embeds it into one HTML file and replaces each evidence `imagePath` with an inline data URL. Keep the JSON and original evidence images in the internal run folder; do not send them to the customer.

## Root object

| Field | Required | Meaning |
|---|---|---|
| `schema` | recommended | `customer-review-input.v1` |
| `projectId` | yes | Stable customer/project identifier; use the existing knowledge-base project ID |
| `revision` | yes | Unique review revision, for example `20261119-1`; change it when questions/options change |
| `company` | yes | Customer-facing company name |
| `createdAt` | optional | Date shown in page header, preferably `YYYY-MM-DD` |
| `title` | optional | Page title; defaults to `客户资料确认` |
| `instructions` | optional | Short customer-facing instruction paragraph |
| `exportPrefix` | optional | Download filename prefix; defaults to `projectId` |
| `csv` | optional | CSV header/field mapping; default matches compile-enterprise-knowledge |
| `issues` | yes | Ordered list of approved items to ask the customer |

Each `issues[]` entry contains:

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable internal item ID, e.g. `P-010-CUS-021` |
| `cusId` | optional | Parent CUS ID shared by multiple cards. Use a distinct card `id` for each independently answered row. |
| `answerId` | yes | Exact answer-row ID expected by the active CUS/KB build, e.g. `P-010-CUS-021.1`; never guess or renumber |
| `linkedAnswers` | optional | Identical decisions only. Array of additional source rows with exact `answerId`, `ledgerQuestion`, `sourceName`, `sourceLocation`. Display all covered sources on the card. A shared reply expands to all rows in CSV. The `exception` choice keeps the details in JSON and exports blank CSV answers for this card. |
| `kind` | optional | `fact` (default), `usage` for file/image/page permissions, or `replacement` for missing or updated materials |
| `product` | yes | Product/model/configuration name shown in the navigation |
| `title` | yes | Short question heading |
| `question` | yes | Plain-language explanation of what the customer is deciding |
| `ledgerQuestion` | recommended | Exact customer question to write back to the CUS sheet; defaults should be set to `question` by the author |
| `originalValues` | yes | Array of `[label, value]` pairs preserving source values or identifying the material and reviewed scope. Use an empty array when the evidence identifies everything. |
| `sourceName` | yes | Original filename or webpage title. For web evidence the card displays the per-source titles instead. Exported to CSV |
| `sourceLocation` | yes | Location context for the CSV, such as a document page, webpage URL or section. Keep CSV column names compatible with the active build. Never use local disk or vault paths |
| `sourcePath` | required for package files | Exact path relative to the screening-package root, with filename. The page labels it `初筛包位置`. For multiple source files, separate each package-relative path with `；`. Never put an absolute, drive-rooted, UNC or vault path here. Omit it for website-only sources. |
| `fields` | yes | Array of correction fields `{key, label, placeholder?}`; may be empty if no correction is needed |
| `choices` | yes | Array `{value, label, detail, requiresCorrection?}` tailored to this issue. Optional `csvAnswer` overrides the answer cell only for that choice and accepts `保留`, `不用` or an empty string. JSON retains the full reply. |
| `evidence` | yes | For a PDF/PPT fact or table question, use `{caption, imagePath}` with a **tightly cropped, yellow-highlighted screenshot** and omit `excerpt` (never paste raw OCR text underneath PDF/PPT screenshots). Reserve `excerpt` for webpages (`sourceUrl`), explicitly highlighted quotes (`highlights`), or text-only files without screenshots. For multi-page photo/video checks (e.g. 第 50–54 页), emit one `evidence[]` entry per page with compressed preview `imagePath` (up to 6 pages per card). For a webpage, add `sourceUrl`, `sourceName`, `location`, `capturedAt` and a screenshot or extract. A pure whole-file usage card may use `{caption, sourceName, location}`. Set `highlighted: false` only on unmarked overview images and omit it / set `true` when highlighted in yellow. |
| `purpose` | optional | One-line explanation of where/why the confirmed answer will be used (e.g. `确认对外产品介绍的可公开口径`) |
| `expectedAnswer` | optional | One-line hint of what kind of reply is needed from the customer |
| `proposedText` | optional | Suggested public wording to confirm on the first screen (e.g. qualification/certificate phrasing) |
| `listGroup` | optional | `{id, title, description?}`. Group **≥ 3 homogeneous pure public-use authorization items** (`可以公开使用 / 仅部分可用 / 不使用 / 稍后确认` — including website cases, multi-page brochure case/photo/logo authorizations, multi-clip PPT demo videos, media files, or whole-file authorizations) sharing the same `listGroup.id` onto ONE grouped checklist screen with a「统一填写空白项」control, per-row `查看原件` zoomable screenshots, and independent `id` / `answerId` exports (distinct from `linkedAnswers` shared answers). Use normal single cards when there are only **1–2** items (single-item `listGroup`s also auto-degrade to single cards in the template). Never use `listGroup` for fact/parameter/conflict/typo/strong-claim/certificate verification items (`kind: "fact"`) or items with conflicting `originalValues`. |
| `priorReviewRequired` | optional | Internal note only; stripped by `build_review_page.py` and never embedded in the customer HTML |

If a choice needs the customer to provide at least one correction field before the answer counts as complete, set `requiresCorrection: true`. The generic `revise` choice also requires a correction value. Do not set it for a choice such as “choose the Chinese version” when the chosen value is already explicit.

Set `correctionField` to an existing field key when a choice must show and require that field only. For example, a group exception can require a field for the affected file, page and decision. Fields dedicated to a choice are omitted from the general correction form.

`imagePath` can be absolute or relative to `questions.json`. Use PNG, JPEG, WebP, or GIF. Make one screenshot per relevant table area rather than a whole-document screenshot. Captions should identify the source and its page/section, for example `英文规格书 · PDF 第 6 页 · P1.56 列`.

For website evidence, add one item per page or relevant section. Use the date of the verified capture and include enough original text to place the value in context. A quotation is displayed as text and an original URL is opened only when clicked. The review HTML still opens offline.

## Minimal example

```json
{
  "schema": "customer-review-input.v1",
  "projectId": "P-010",
  "revision": "20261119-1",
  "company": "示例公司",
  "createdAt": "2026-11-19",
  "title": "产品资料确认",
  "instructions": "请看标亮截图并选择处理方式。需要修改时填写正确值。",
  "exportPrefix": "P-010",
  "issues": [
    {
      "id": "P-010-CUS-021",
      "answerId": "P-010-CUS-021.1",
      "product": "示例产品 · Model-A",
      "title": "整机尺寸采用哪一版？",
      "question": "中文和英文规格书写了不同尺寸。请选定对外使用的一版。",
      "ledgerQuestion": "Model-A 的整机尺寸采用中文还是英文规格？",
      "originalValues": [
        ["中文规格书", "120 × 80 × 30 mm"],
        ["英文规格书", "120 × 85 × 30 mm"]
      ],
      "sourceName": "Model-A-规格书.pdf",
      "sourcePath": "01_产品规格书/Model-A/Model-A-规格书.pdf",
      "sourceLocation": "PDF 第 4 页，尺寸规格表，Unit Dimension 行",
      "fields": [
        {"key": "dimensions", "label": "正确整机尺寸", "placeholder": "请写长 × 宽 × 深，并注明单位"}
      ],
      "choices": [
        {"value": "version_cn", "label": "采用中文尺寸", "detail": "120 × 80 × 30 mm"},
        {"value": "version_en", "label": "采用英文尺寸", "detail": "120 × 85 × 30 mm"},
        {"value": "revise", "label": "按我填写的内容修改", "detail": "请填写正确数值和单位", "requiresCorrection": true},
        {"value": "exclude", "label": "暂不使用此参数", "detail": "对外资料暂不采用"},
        {"value": "pending", "label": "还需要内部确认", "detail": "请说明待确认事项或预计回复时间"}
      ],
      "evidence": [
        {"caption": "中文规格书 · PDF 第 4 页 · Unit Dimension", "imagePath": "evidence/model-a-cn-p4.png"},
        {"caption": "英文规格书 · PDF 第 4 页 · Unit Dimension", "imagePath": "evidence/model-a-en-p4.png"}
      ]
    }
  ]
}
```

Default CSV headers and answer mapping:

```json
{
  "csv": {
    "headers": ["编号", "要确认的问题", "原文件名", "在初筛包里的位置", "回答（保留 / 不用 / 文字）"],
    "columns": ["answerId", "question", "sourceName", "sourceLocation", "answerText"]
  }
}
```

For compatibility with `compile-enterprise-knowledge/scripts/apply_answers.py`, copy the active CSV headers and answer IDs, including labels such as `问题001`. The current location header may be `在文件里的位置`. For a binary row use an empty `csvAnswer` for partial approval or deferral and collect its details in JSON. For a text row omit the override so the exported answer carries the approved scope and the customer's notes.

## Customer feedback data

The JSON export contains:

- `schema`, `projectId`, `reviewRevision`, and export time;
- each stable `id` and `answerId`, selected choice, correction values, applicability, note, and rendered `answerText`;
- the exact question, source filename, and source location for traceability.

The CSV export contains one row per issue, including unanswered items with an empty answer. Keep the file's CUS IDs and header row intact; blank rows are intentionally ignored when the knowledge-base workflow reads answers.

---

# Internal governance review format (`--mode internal`)

Use `--mode internal` for **internal-only** MAT / ANM / TERM / D / CUS triage pages. Internal review pages are strictly isolated from customer delivery: `build_review_page.py` refuses to build internal payloads in `customer` mode, refuses to write internal HTML into `交付客户/` (or `customer-delivery` / `to-customer`), embeds a top warning banner (`内部审核专用 · 严禁发给客户`), and exports `governance-decisions.v1` JSON instead of customer CSV.

## Internal root object

| Field | Required | Meaning |
|---|---|---|
| `schema` | yes (or `mode: "internal"`) | `internal-review-input.v1` (at least one of `schema: "internal-review-input.v1"` or `mode: "internal"` is required to prevent customer JSON from being built in internal mode) |
| `mode` | optional (or `schema`) | `internal` (rejects `customer`, `customer-review-input.v1`, or root `csv`) |
| `projectId` | yes | Stable project ID (e.g. `P-010`) |
| `revision` | yes | Unique review revision (e.g. `20261124-1`) |
| `company` | optional | Company name |
| `createdAt` | optional | Date string (`YYYY-MM-DD`) |
| `title` | optional | Page title; defaults to `内部待办决策页` |
| `instructions` | optional | Short instruction line shown under KPI cards |
| `exportPrefix` | optional | Export filename prefix; defaults to `projectId` |
| `summary` | optional | Dual-count KPI overrides: `{actionableGroups?, autoResolvedGroups?, riskRetainedGroups?, cusPendingGroups?, totalEvidenceCount?}`. Auto-computed if omitted. |
| `issues` | yes (may be empty if `autoResolved` or `riskRetained` is non-empty) | Ordered list of actionable internal decision groups |
| `autoResolved` | optional | Collapsed audit records closed by versioned rules: `[{id, title, ledger?, category?, ruleVersion?, evidenceCount?, reason?, members?}]` |
| `riskRetained` | optional | Collapsed risk-retained records (still carry ⚠, excluded from todo count): `[{id, ledger?, title, category?, evidenceCount?, reason?, riskNote?, vaultLinks?, members?}]` |
| `cusSummary` | optional | Overview of CUS batch status: `{draftGroups?, sentGroups?, totalGroups?, items?: [{id, title, status?, batchId?, kind?, evidenceCount?}]}` |

## Internal `issues[]` entry (one decision group)

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable group ID (e.g. `P-010-MAT-007-G1`, `P-010-ANM-001`) |
| `rootKey` | optional | Stable root-cause key carried straight into `governance-decisions.json`; defaults to `id` |
| `ledger` | optional | `MAT`, `ANM`, `CUS`, `TERM`, `D`, or `OTHER` (defaults to `ANM`) |
| `category` | optional | Short category label (e.g. `词项审核`, `尺寸图型号`, `表格精校`, `D类文件`) |
| `product` / `scope` | optional | Scope or product line label |
| `title` | yes | Short group summary |
| `question` | yes | What internal decision is needed and why |
| `evidenceCount` | optional | Total evidence items covered by this group (pages/terms/drawings); defaults to `members.length` or `evidence.length` |
| `recommendedAction` | optional | Choice `value` recommended by rules/Agent (must match a choice in `choices[]`) |
| `recommendedReason` | optional | Why the system recommends that action |
| `impactSummary` | optional | Human-readable impact summary (e.g. `影响 142 个文本块，涉及 18 份资料`) |
| `ruleVersion` | optional | Rule/dictionary version string |
| `owner` | optional | Internal owner (e.g. `知识库专员`) |
| `internalNote` | optional | Internal review context (rendered in internal mode only; forbidden in customer mode) |
| `sourceName` / `sourceLocation` / `sourcePath` | optional | Internal source reference (vault or package paths allowed in internal mode) |
| `vaultLinks` | optional | Array of `{label, path}` (or plain path strings) referencing vault notes |
| `originalValues` | optional | Array of `[label, value]` pairs |
| `members` | optional | Group evidence items supporting bulk select + per-item exclusion: `[{memberId, label, detail?, sourceName?, location?, removedText?, restoreBenefit?, suggestion?, imagePath?, selected?: true, meta?: [[k, v]]}]`. `removedText` / `restoreBenefit` / `suggestion` surface exact removed sentences and recommendations for cleanup triage. `imagePath` is embedded as Base64 and zoomable. |
| `evidence` | optional | Representative images/excerpts/URLs (`{caption, imagePath?, excerpt?, highlights?, sourceUrl?, sourceName?, location?, capturedAt?}`). Each issue must provide at least one of `evidence`, `members`, or `originalValues`. |
| `fields` | optional | Additional fields `{key, label, placeholder?}` (e.g. confirmed model name or customer-facing CUS question) |
| `choices` | yes | Array `{value, label, detail, targetStatus?, requiresCorrection?, correctionField?}` |

## Internal decisions export (`governance-decisions.v1`)

Exported from the internal HTML page for `governance.py collect` (and re-importable into the same HTML revision):

```json
{
  "schema": "governance-decisions.v1",
  "mode": "internal",
  "projectId": "P-010",
  "reviewRevision": "20261124-1",
  "exportedAt": "2026-11-24T03:00:00.000Z",
  "reviewer": {"name": "知识库专员", "team": "知识库治理"},
  "summary": {"totalGroups": 3, "decidedGroups": 3, "undecidedGroups": 0},
  "decisions": [
    {
      "id": "P-010-MAT-007-G1",
      "rootKey": "dimension_drawing_model:neighbor_title",
      "ledger": "MAT",
      "category": "尺寸图型号",
      "decision": "confirm_model",
      "decisionLabel": "按相邻规格标题批量确认型号",
      "targetStatus": "closed",
      "ruleVersion": "v1",
      "selectedMembers": ["item-01|page 3", "item-02|page 5"],
      "excludedMembers": ["item-03|page 8"],
      "values": {},
      "applicability": "",
      "note": "第 8 页为通用框架图，排除后单独保留待确认",
      "updatedAt": "2026-11-24T02:58:00.000Z"
    }
  ]
}
```

## 客户页交付检查

客户确认只保留影响实际对外引用、内部核对仍无法解决的决策。未标款号、装饰图、物流、评价、行业知识库和已能解释的数字差异在内部消化。确需认款时用 publicationReason 记录具体用途和误配后果，并附正确原图。涉及敏感资料时只索取获准的脱敏替换件，提供准确的原件定位，不随页暴露敏感图。

1. 在工作目录准备 questions.json。逐题核对主体、时间、单位、相邻列、每个值的原句、位置和可直接选择的答案。仅同类纯授权使用 listGroup。三张以上仅需更新的证书可设 certificateRenewal 为 true，逐项保留原有效期、相同选项和字段、独立 answerId，程序自动生成专用清单。证书主体、参数冲突仍单独核对。
2. 先生成本地预览和 preview-report.json。打开预览独立复核每一项的必要性、引用依据、图片清晰度、隐私、选项、台账及导出。如不合格则退回修改并重新预览。不得机械填写复核记录。
3. 将报告内 review 对象另存为 review.json，保留 contentSha256，reviewer 写实际复核人或复核 Agent 名称，items 中每个回答编号填写具体提问理由和核对结果。再传 --review 生成正式版。脚本验证复核范围和内容指纹，不能替代事实判断。记录仅内部保存，不嵌入客户页。改动数据、图片或模板后须重做复核。
