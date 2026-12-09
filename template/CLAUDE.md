# CLAUDE.md (template)

This is a sample of the instructions file Claude Code reads at the start of every session.
Copy it to the root of your own project as `CLAUDE.md` and replace the placeholders in <angle brackets>.

## 1. The project
<Company> is a cloud kitchen company with <N> kitchens in <cities>. We build its data pipeline in Microsoft Fabric.
I am learning: explain in simple words and show me the result of every step.

## 2. My setup
- Fabric workspace: `<your_workspace>`.
- Tools on this laptop: the Fabric MCP server, the Fabric CLI (`fab`) and the Azure CLI. Use them yourself.
- The data is SQLite files in `data/`.
- Every table and column is in data_dictionary.md; business rules are in domain_context.md. Read them before cleaning anything.

## 3. Names we always use
- Lakehouses: `lh_bronze`, `lh_silver`, `lh_gold`.
- Tables: `bronze_<table>`, `silver_<table>`, `silver_rejects`, `dim_<thing>`, `fact_sales`.
- Notebooks: `nb_00_config`, `nb_01_bronze`, `nb_02_silver`, `nb_03_gold`. Pipeline: `pl_daily`.
- Semantic model: `sm_<project>_sales`. Report: `rpt_<project>_sales`.

## 4. How we build
- Spark notebooks, `lh_bronze` as the default lakehouse; reach the others by name.
- `nb_01` to `nb_03` start with `%run nb_00_config`.
- Every notebook ends with a check that prints PASS or FAIL.
- I review every plan in plan mode and approve it before you build.
- Never put a password, key or token in a file.

## 5. Rules we added
Every time we fix a mistake, add one line here. Examples:
- If a Fabric create fails with "not found" or a conflict, check the capacity state first: a paused capacity refuses everything.
- In Git Bash, set `MSYS_NO_PATHCONV=1` before commands with paths that start with `/`.
