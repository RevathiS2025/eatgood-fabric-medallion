# Eat Good · Fabric medallion pipeline

A cloud kitchen company (75 kitchens in Mumbai, Bengaluru, Hyderabad and Chennai) needs one trusted sales report. This project builds it in **Microsoft Fabric**: raw SQLite order files → bronze → silver → gold → a semantic model and a Power BI report, run by one daily pipeline.

The data is **synthetic**.

▶ **Walkthrough video (setup, data and each step as points, with light music, 3 min):** [`video/eatgood_walkthrough_music.mp4`](video/eatgood_walkthrough_music.mp4) · subtitles in [`video/subtitles.srt`](video/subtitles.srt)

📊 **Slides (PowerPoint):** [`docs/eatgood_walkthrough.pptx`](docs/eatgood_walkthrough.pptx)

![Report, Oct 2026](docs/report_oct2026.png)

## How it fits together

| Step | Item in Fabric | What it does |
|---|---|---|
| Config | `nb_00_config` | Every name and path in one place |
| Bronze | `nb_01_bronze` → `lh_bronze` | Copies the `.db` files and lands them as `bronze_*` tables. Small tables are replaced each run; orders and order lines load only rows newer than the latest `_loaded_at` |
| Silver | `nb_02_silver` → `lh_silver` | Keeps the latest copy of each order, maps city spellings to the four real cities, converts paise to rupees, sets junk lines aside in `silver_rejects` with the reason |
| Gold | `nb_03_gold` → `lh_gold` | `dim_*` tables and `fact_sales` (delivered orders only; food sales come from the order lines, never the order's `food_value`) |
| Model | `sm_eatgood_sales` | Revenue, Delivered orders, Avg order value, Items per order, each against the same days of the previous month |
| Report | `rpt_eatgood_sales` | One page: 4 KPI cards, daily revenue with a 7-day average, cities, channels and menu items |
| Pipeline | `pl_daily` | Runs bronze → silver → gold, each only if the step before succeeded; all three share one Spark session |

Every notebook ends with a check that prints PASS or FAIL.

## Shared Spark session
`pl_daily` avoids HTTP 430 by turning on **high concurrency for pipelines** in the workspace Spark settings and giving all three notebook activities the same session tag (`eatgood_daily`). They must also keep the same default lakehouse (`lh_bronze`).

## Repo layout
- `notebooks/` – the four Spark notebooks
- `fabric/` – exported definitions: `pl_daily.DataPipeline`, `sm_eatgood_sales.SemanticModel` (TMDL), `rpt_eatgood_sales.Report` (PBIR)
- `docs/` – [Finance reconciliation](docs/reconciliation.md) and the report screenshot
- `data_dictionary.md`, `domain_context.md`, `terms.md`, `eatgood_erd.png`, `report_mockup.png` – the data dictionary, business rules, glossary, ERD and the report layout mockup
- `video/` – script that builds the video and the subtitles
- `template/CLAUDE.md` – a sample instructions file for Claude Code (the author's own working file is not published)

## Setup (Windows), checked against the official docs
- Accounts: a paid Claude plan or Console account; a Microsoft work or school account; an Azure subscription with a Fabric capacity or the Fabric trial; Power BI Pro, PPU or trial to create and view reports on a capacity below F64.
- Install: Claude Code (`irm https://claude.ai/install.ps1 | iex`), Node.js 22+, Python 3.10 to 3.14, Azure CLI, Fabric CLI (`pip install ms-fabric-cli`). Optional: VS Code, Git for Windows, GitHub CLI.
- Connect: `az login`, `fab auth login`, `claude mcp add fabric -- cmd /c npx -y @microsoft/fabric-mcp@latest server start --mode all`, `claude mcp list`.

## Rebuild it
1. Create a Fabric workspace and the lakehouses `lh_bronze`, `lh_silver`, `lh_gold`.
2. Get the two source files (`eatgood_drop1.db`, `eatgood_drop2.db`; not in this repo, 142 MB) and upload them to `lh_bronze` under `Files/source` (for example `fab cp`).
3. Import the notebooks and the items in `fabric/` (for example `fab import`). The exported files contain the workspace and item IDs of the original workspace; point them at your own.
4. Run `pl_daily`.

## Results and open items
- Revenue matches Finance's books to the paisa (₹178,157,138.38 for Aug 2026 to 7 Nov 2026).
- Delivered orders differ by 169 (358,320 vs 358,151): orders whose every line is junk leave the model. Whether they should still count is an open business question. See [`docs/reconciliation.md`](docs/reconciliation.md).
- The "vs prior" cells in the two tables are not coloured red and green yet.
- `pl_daily` has no daily schedule yet.
- The report's Month slicer is saved on the latest month, but it can be cleared to "All", where "vs previous month" has no meaning.

## Licence
MIT, see [`LICENSE`](LICENSE).
