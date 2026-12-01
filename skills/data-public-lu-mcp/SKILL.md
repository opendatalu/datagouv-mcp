---
name: data-public-lu-mcp
description: Use this skill whenever the user wants to search, explore, or analyze open data from Luxembourg's national open data portal (data.public.lu). Trigger this skill when the user asks about Luxembourg datasets, open data Luxembourg, Luxembourg government data, statistics, geographic data, or any public data from Luxembourg. Also trigger when the user mentions the MCP at mcp.data.public.lu, or asks questions like "find Luxembourg datasets about X", "what data is available on Y in Luxembourg", "search for open data on Z". This skill guides the Agent (Claude for example) to use the connected data.public.lu MCP server tools effectively — always use it rather than guessing, even forseemingly simple open data queries about Luxembourg.
compatibility: Requires the data.public.lu MCP server connected at https://mcp.data.public.lu/mcp
---

# data.public.lu MCP Skill

This skill helps you use the **data.public.lu MCP server** — Luxembourg's national open data portal — effectively. The server exposes Luxembourg government, geographic, statistical, and administrative datasets through a set of structured tools.

> **Before you begin**: Confirm that the `data.public.lu` (datagouv-mcp) MCP server is connected. If not, ask the user to add `https://mcp.data.public.lu/mcp` as an MCP server in their settings.

---

## Available MCP Tools

The MCP server provides the following tools. Always prefer these tools over web browsing or guessing.

| Tool | When to use |
|------|-------------|
| `search_datasets` | Find datasets by keyword or topic |
| `get_dataset_info` | Get full metadata for a known dataset ID |
| `list_dataset_resources` | List all files/resources within a dataset |
| `get_resource_info` | Get details about a specific resource (file format, size, URL, etc.). Use the returned URL to fetch the file directly |
| `search_dataservices` | Find registered external APIs linked to data.public.lu |
| `get_dataservice_info` | Get details about a specific dataservice/API |
| `get_dataservice_openapi_spec` | Retrieve the OpenAPI spec for a dataservice |
| `search_organizations` | Find publishing organizations (e.g. "STATEC", "Service information et presse") |

---

## Critical Search Rules (learned from real experiments)

> ⚠️ **AND-only logic**: `search_datasets` uses strict AND between every word. Multi-word queries
> almost always return 0 results. **Always use single short keywords (1–3 words max).**
>
> - "abeilles pollinisateurs" → 0 results
> - "pollen" → 2 results ✓
> - "criminalité" → 2 results ✓
> - "infractions police" → 0 results
> - "police" → 8 results ✓
>
> If the first language returns 0, immediately retry in another language before concluding the
> data doesn't exist.

---

## Standard Workflow

Follow this sequence for most user queries:

### 1. Search for datasets
Use `search_datasets` with a single short keyword. Try French first (the portal is primarily FR),
then English, then German if needed.

```
search_datasets(query="pollen", page_size=5)
search_datasets(query="police", page_size=5)
search_datasets(query="cadastre", page_size=5)
```

**Tips:**
- **One concept per search** — never combine two nouns in the same query
- Try synonyms one at a time: "emploi" then "travail" then "chômage" separately
- `page_size` defaults to 10; use `page=2`, `page=3` to paginate through results
- The portal has content in FR, DE, EN, LU — try multiple languages if first results are poor

### 2. Get dataset details
Once you have a dataset ID (from search results), use `get_dataset_info` to retrieve full metadata:
- Description, license, organization, update frequency
- Tags and themes
- Number of resources

```
get_dataset_info(dataset_id="<id-from-search>")
```

### 3. List resources
Use `list_dataset_resources` to see what files are actually available within the dataset:
- Format (CSV, GeoJSON, XLSX, Shapefile, PDF…)
- File size, last update
- Resource IDs and URLs needed to fetch the data

```
list_dataset_resources(dataset_id="<id>")
```

### 4. Access the data
The server does **not** serve row-level queries or file contents: it exposes metadata only.
To read the actual data, get the resource URL with `get_resource_info` and fetch the file
directly with your own tools (web fetch, `curl`, or code execution):

```
get_resource_info(resource_id="<rid>")   # → URL, format, size
# then download the URL and parse it yourself (CSV, JSON, XLSX…)
```

- Preview first (e.g. the first 20 rows) before loading a whole file.
- For large files, filter/aggregate in code instead of printing everything.
- For PDF, Shapefile, or JS-rendered HTML (LuStat), see *Error Handling* below.
- For deeper analysis, hand over to the `data-lu-analyst` skill.

### 5. Explore dataservices
Use `search_dataservices` + `get_dataservice_info` when the user needs a live API (e.g., address lookup, company registry). These are external APIs registered in the catalog.

---

## Output Formatting Guidelines

When presenting results to the user:

**For dataset lists:**
- Show title, organization, last update, and a brief description
- Include the dataset URL: `https://data.public.lu/datasets/<slug-or-id>/`
- Note the license (important for reuse)

**For resource exploration:**
- Highlight the format and size (helps user decide what to download vs. query)
- For GeoJSON/Shapefile: mention it's geographic data usable in QGIS, ArcGIS, etc.
- For CSV/JSON/XLSX: offer to download and analyze it (see the `data-lu-analyst` skill)

**For data you fetched yourself:**
- Present results as a clean table when possible
- Mention the total record count vs. what you actually loaded (sample or full)
- Offer to filter further or export

---

## Common Dataset Categories on data.public.lu

The portal is organized by theme. Here are key domains and useful search terms:

| Domain | French search terms | Notes |
|--------|-------------------|-------|
| Geography | "orthophoto", "cadastre", "PAG", "géoportail", "frontières" | ACT is main producer |
| Population | "population", "recensement", "démographie", "commune" | STATEC publishes these |
| Transport | "mobilité", "bus", "train", "CFL", "RGTR", "trafic", "route" | MMTP/Administration des ponts |
| Economy | "PIB", "emploi", "chômage", "entreprises", "STATEC" | STATEC, IGSS |
| Environment | "qualité air", "eau", "déchets", "biodiversité", "natura 2000" | Administration de l'environnement |
| Housing/Real estate | "logement", "loyer", "construction", "permis" | Observatoire de l'Habitat |
| Education | "école", "enseignement", "élèves" | MENJE |
| Health | "santé", "hôpital", "médecins" | Ministry of Health |
| Finance/Budget | "budget", "finances publiques", "dépenses" | Ministry of Finance |

---

## Biodiversity & Nature Data: Special Pattern

Some datasets on data.public.lu — especially from the **National Museum of Natural History Luxembourg (MNHNL)** — are **harvested from or linked to GBIF** (Global Biodiversity Information Facility). This applies to datasets covering species observations, insects (including wild bees), flora, and fauna.

**What this means in practice:**
- The dataset entry on data.public.lu may have **no direct file downloads** — instead, it points to GBIF
- Use `get_dataset_info` and `list_dataset_resources` to check; if resources are empty, look for a `harvest.remote_url` pointing to GBIF
- For bee/pollinator data specifically, also try these search terms: `"pollinisateurs"`, `"abeilles sauvages"`, `"Hymenoptera"`, `"insectes"`, `"faune"`
- The **BeeFirst project** (Luxembourg Institute of Science and Technology / LIST) has published research data on colony losses, Varroa, and pesticide residues in pollen — search `"BeeFirst"` or `"LIST apiculture"`
- The **pollen dataset** (`search_datasets(query="pollen")`) contains daily pollen concentration data since 1992 — useful as a proxy for bee foraging resources

**Tip:** If a biodiversity query yields thin results on data.public.lu, mention to the user that the full occurrence data is likely on [GBIF Luxembourg](https://www.gbif.org/country/LU/summary) and link them there.

---

## Error Handling & Edge Cases

**No results found:**
- Try the query in another language (FR ↔ EN ↔ DE) — one word at a time
- Broaden the search term (e.g. "crime" instead of "criminalité")
- Some datasets may be on the French data.gouv.fr (a different portal and MCP) — ask the user if they meant Luxembourg specifically

**Resource not directly readable:**
- PDF, Shapefile, GML, or JS-rendered HTML pages cannot be read as tables
- Retrieve the download URL via `get_resource_info` and direct the user to download it
- Mention compatible software: QGIS for geo data, Excel/LibreOffice for spreadsheets

**Large datasets:**
- Use pagination (`page`, `page_size`) on search/list tools to avoid overwhelming responses
- When fetching a big file yourself, preview a sample and aggregate in code

**Known dataset patterns (from real experiments):**
- **Justice de Paix (610 PDFs)**: Huge dataset from the Administration judiciaire — all individual court rulings as PDFs. Zero structured data, not analysable programmatically. Flag immediately and set expectations.
- **Police Grand-Ducale reports**: Annual PDFs only; statistics exist as press release summaries on gouvernement.lu but are not in machine-readable format on data.public.lu. License is "not specified" — flag this for any commercial use.
- **STATEC criminalité / activités judiciaires**: Resources link to LuStat HTML tables (JS-rendered). `web_fetch` will fail. Direct the user to the LuStat portal for manual CSV export.
- **Pollen dataset**: Has a 31MB JSON archive and a CSV — both accessible via direct URL. Good for time-series analysis dating back to 1992.
- **ACT orthophoto / cadastre**: GeoJSON and GML formats — geographic data requiring QGIS or similar. Download URLs work directly.

**EU regulatory context to flag when relevant:**
- Many datasets carry "License Not Specified" — under EU challenge #4 (inconsistent licensing), this is a known systemic issue. Always warn users before they build commercial products on unlicensed data. Recommend they contact info@data.public.lu for clarification.
- STATEC data is generally safe (CC0 or implied public domain). Police and justice data licensing is unclear.

---

## Example Prompts This Skill Handles

- "Find datasets about Luxembourg road traffic"
- "What open data exists on Luxembourg housing prices?"
- "List the resources in the orthophoto 2023 dataset"
- "Show me population data by commune for 2022"
- "Is there a live API for Luxembourg addresses?"
- "Search for environmental datasets published by the Administration de l'environnement"
- "Which organizations publish data on data.public.lu?"
- "Download the CSV from dataset X and keep only commune = 'Esch-sur-Alzette'"

---

## Reference: Key Organizations on data.public.lu

| Abbreviation | Full name | Type of data |
|---|---|---|
| ACT | Administration du Cadastre et de la Topographie | Geographic, aerial imagery |
| STATEC | Institut national de la statistique | Statistics, economics, demographics |
| MMTP | Ministère de la Mobilité et des Travaux Publics | Transport, infrastructure |
| MENJE | Ministère de l'Éducation nationale | Education |
| IGSS | Inspection Générale de la Sécurité Sociale | Social security, employment |
| MDDI | Ministère du Développement durable | Environment, spatial planning |
| CTIE | Centre des technologies de l'information de l'État | IT, digital data |

---

## Quick Tips for Great Results

1. **Always paginate search results** — the most relevant dataset may not be on page 1
2. **Check the update date** — some datasets are live-updated, others are annual snapshots
3. **License matters** — most data is CC0 or ODbL (free reuse), but always check before publishing derived work
4. **Combine tools** — use `search_datasets` → `get_dataset_info` → `list_dataset_resources` → `get_resource_info` → fetch the file URL as a pipeline
5. **Multilingual portal** — the same dataset may have French, German, or English metadata; search in multiple languages if needed
