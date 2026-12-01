---
name: data-lu-analyst
description: Use this skill whenever the user wants to analyze, visualize, find trends, forecast, or get insights from a dataset found via the data.public.lu MCP (data-public-lu-mcp skill). Trigger immediately after a dataset or resource has been identified — or whenever the user says things like "analyze this", "show me a chart", "find trends", "what does the data say", "make a graph", "download and analyze", "what are the insights", "forecast", or "suggest recommendations" about Luxembourg open data. Works for any dataset format: CSV, JSON, JSONL, HTML tables (LuStat), XLSX, or PDF. Always produces BOTH an inline interactive chart AND a downloadable HTML report.
compatibility: Requires the data.public.lu MCP (datagouv-lu tools) and the ability to download a file from a URL (web fetch, curl or code execution). For XLSX files, also uses the file-reading skill.
---
# data.public.lu — Data Analyst Skill

This skill takes any dataset or resource already identified via the `data-public-lu-mcp` skill
and delivers: **data download (by URL) → inspection → descriptive stats → trend detection → forecast →
policy suggestions → charts (inline + downloadable)**.

> **Prerequisites**: You need a `resource_id` or `dataset_id` from a prior search. If not yet
> identified, run the `data-public-lu-mcp` skill first, then return here.

---

## Full Workflow (always follow in order)

### Step 1 — Assess the resource format

Call `get_resource_info(resource_id)` to check format, size, and the file URL. The MCP server only exposes metadata: you download
the file yourself from that URL (web fetch, `curl`, or code execution).

Then follow this decision tree:

| Format             | Size | Action                                                                   |
| ------------------ | ---- | ------------------------------------------------------------------------ |
| CSV / JSON / JSONL | Any  | Download from the resource URL, preview the first 20 rows             |
| HTML (LuStat URL)  | —   | `web_fetch` the URL — will likely fail (JS-rendered), use fallback    |
| XLSX               | —   | Download the file and read it with the file-reading skill / pandas     |
| PDF                | —   | Explain limitation; extract key figures via`web_fetch` on the PDF URL  |
| API resource       | —   | Use`get_dataservice_openapi_spec`, then call the endpoint              |

> ⚠️ **EU Data Quality Warning (Challenge #5)**: Many Luxembourg datasets suffer from the EU-wide
> problem of poor metadata, outdated content, and non-machine-readable formats. Before deep
> analysis, always note the dataset's last update date and flag if it's more than 12 months old.
> Data quality issues are systemic, not bugs — set expectations with the user accordingly.

---

### Step 2 — Preview the data (always 20 rows first)

Download the file from the URL given by `get_resource_info` and look at the first 20 rows only
(e.g. `curl -L <url> | head -n 21` for CSV, or `pandas.read_csv(url, nrows=20)`).

During preview, identify:

- **Column names and inferred types** (date, numeric, categorical, text)
- **Date/time column?** → time series path
- **Multiple numeric columns?** → correlation path
- **Single categorical + count?** → breakdown/ranking path
- **Data quality issues**: missing values, inconsistent formats, outliers

Tell the user what you found before proceeding.

---

### Step 3 — Load full dataset

Once structure is clear, load the full file in code (not by printing it into the chat):

- Small datasets (<5k rows): load everything
- Medium (5k–50k): load everything but only display aggregates and samples
- Large (>50k): analyze with code (groupby, resample); if you must sample, say so clearly and
  make the sampling reproducible (time-ordered or seeded random)

---

### Step 4 — Analysis pipeline

Run all applicable analyses. Always show your reasoning.

#### 4a. Descriptive statistics

For each numeric column compute:

- Min, max, mean, median
- Standard deviation (flag values > 2σ as anomalies)
- % missing / null

For each categorical column:

- Top 5 values by frequency
- Total unique count

#### 4b. Trend detection (if time column exists)

- Sort by date ascending
- Compute period-over-period change (YoY or MoM depending on granularity)
- Identify: overall direction (up/down/flat), peak period, trough period
- Detect structural breaks (sudden jumps/drops > 20% in one period)

#### 4c. Forecasting (if 5+ time points available)

Use linear regression logic to project the next 2–3 periods:

- State the trend equation: `y = a·x + b`
- Provide point forecast + note uncertainty increases with distance
- Flag if data is too volatile or too sparse for reliable forecasting

#### 4d. Correlation (if 2+ numeric columns)

- Identify strongly correlated pairs (|r| > 0.6)
- Note direction (positive/negative) and suggest causation hypotheses carefully

#### 4e. Anomaly highlight

- List any data points that stand out (>2σ, sudden reversal, gap in time series)
- Do not discard them — anomalies are often the most interesting findings

---

### Step 5 — Inline chart (React artifact)

Create a React artifact with Recharts. Read `references/chart-templates.md` to pick the right
chart type and copy the appropriate template. Always:

- Include a clear title and axis labels
- Add a tooltip showing exact values on hover
- Use Luxembourg brand colors where appropriate: `#003F6B` (dark blue), `#EF4135` (red)
- For time series: x-axis = date, y-axis = main metric
- For multi-series: use a legend
- Include a forecast line in a **dashed** style if forecasting was done

> Read `references/chart-templates.md` before writing any chart code.

---

### Step 6 — Downloadable HTML report

Save a complete self-contained HTML file to `/mnt/user-data/outputs/` named after the dataset
(e.g. `criminalite-analysis.html`). The report must include:

1. **Header**: Dataset title, source URL, date of analysis, license
2. **Executive summary**: 3–5 bullet key findings (plain language, no jargon)
3. **Data overview**: row count, column list, date range
4. **Charts**: static Chart.js charts (load from cdnjs) — line, bar, or combo
5. **Trend analysis**: narrative + numbers
6. **Forecast**: projected values table + caveat
7. **Anomalies**: flagged data points with context
8. **Policy suggestions**: see Step 7
9. **Footer**: "Data sourced from data.public.lu — Open Data Luxembourg"

Use clean, professional styling. No external fonts needed — system sans-serif is fine.
The file must be fully self-contained (no external dependencies except cdnjs Chart.js).

After saving, call `present_files` so the user can download it.

---

### Step 7 — Policy suggestions

Write 3–5 concrete, actionable suggestions based on the data findings. Format them as:

```
💡 Suggestion 1: [Short title]
   Finding: [What the data shows]
   Action: [Specific recommended action]
   Who: [Which authority or stakeholder should act]
```

Suggestions must be grounded in the data — never generic. Calibrate language to the domain
(justice, environment, transport, health, etc.).

---

## Download Failure — Fallback Strategy

Downloading the file yourself can fail in these known situations:

- **JS-rendered HTML (LuStat)** — returns an empty page
- **Blocked or timing-out URL**, or a file too large to fetch in one go
- **Unsupported format** (PDF with no extractable text, proprietary formats)

**When the download fails, do not retry in a loop — switch to this fallback:**

1. **Try once more with another method** (e.g. `curl -L` instead of web fetch, or a streaming/partial download for large files).
2. **If the URL is blocked or returns no data**, search for official figures via `web_search`:

   - Use the dataset title + year + organization name as search terms
   - Target official government press releases, STATEC publications, or Police Grand-Ducale reports
   - Collect figures across multiple years to reconstruct a time series manually
3. **Build the dataset in memory** from the figures found, then proceed with Steps 4–7 as normal (analysis, charts, report, suggestions). Always note in the report that data was sourced from official publications rather than the raw file, and include the source URLs.

**Tell the user** when falling back: "I couldn't download the raw file — I'm retrieving official figures from published reports instead."

---

## EU Open Data Challenges — What to Flag in Reports

When delivering analysis, always add a brief "Data Context" note that flags any relevant EU-wide
structural issues affecting the dataset. These are not Luxembourg-specific bugs — they are known
systemic challenges documented in the EU Open Data Maturity reports and Commission strategy papers.

Flag the relevant challenge(s) when applicable:

| Challenge                             | When to flag                                        | What to say                                                                                                                     |
| ------------------------------------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **#4 — Unspecified licensing** | License field is empty or "not specified"           | "Commercial reuse requires license clarification. Contact info@data.public.lu."                                                 |
| **#5 — Poor data quality**     | Missing values, outdated data, inconsistent formats | "This dataset shows data quality gaps typical of EU open data. Treat findings as indicative, not definitive."                   |
| **#6 — Format silos**          | Data in PDF, HTML table, proprietary format         | "Raw data is not machine-readable — a known EU interoperability challenge. Analysis based on extracted figures."               |
| **#8 — No impact measurement** | Dataset has 0 downloads or no reuse records         | "Low reuse signals this data may not have been validated by the community. Cross-check key figures with official publications." |

This positions the analysis honestly and educates the user about the broader data ecosystem.

---

## Format-Specific Notes

### LuStat HTML resources (STATEC)

Many STATEC datasets link to `lustat.statec.lu` interactive tables (HTML format, no CSV).

- `web_fetch` the URL and extract the table data from the page text
- If the page requires JavaScript to render (returns empty or permission error), tell the user and suggest they manually export the table from the LuStat interface as CSV, then re-upload it
- As a fallback, use `web_search` with STATEC publication names to find the figures in press releases or PDF summaries

### PDF reports (Police, ministries)

- PDFs are not tabular: download the PDF from its URL and try text extraction (or `web_fetch`)
- If not: tell the user, offer to work with figures they paste manually into chat

### Large JSON archives (e.g. Pollen dataset, 31MB)

- Always start by inspecting only the first few records to check structure
- JSON may be a list of objects or nested — describe the schema before loading more
- For very large JSON, process it in a streaming fashion or on a sample, and state which

---

## Chart Type Selection Guide

| Data shape                 | Best chart         | Template to use       |
| -------------------------- | ------------------ | --------------------- |
| Single metric over time    | Line chart         | `time-series-line`  |
| Multiple metrics over time | Multi-line or area | `time-series-multi` |
| Categories ranked by value | Horizontal bar     | `bar-horizontal`    |
| Categories over time       | Grouped bar        | `bar-grouped`       |
| Distribution of values     | Histogram          | `histogram`         |
| Two numeric variables      | Scatter            | `scatter`           |
| Part-of-whole              | Stacked bar or pie | `stacked-bar`       |

Full templates → `references/chart-templates.md`

---

## Output Checklist

Before finishing, confirm you have delivered:

- [ ] Data preview summary (columns, row count, date range)
- [ ] Descriptive statistics
- [ ] Trend analysis (if time data available)
- [ ] Forecast (if 5+ time points)
- [ ] Anomalies flagged
- [ ] Inline React chart (artifact)
- [ ] Downloadable HTML report (via `present_files`)
- [ ] 3–5 policy suggestions

If the data format prevented full analysis (PDF, LuStat JS-rendered), clearly state what was
possible and what requires manual steps from the user.
