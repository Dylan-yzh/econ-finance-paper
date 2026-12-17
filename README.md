# Econ Finance Paper

[简体中文](README.zh-CN.md) · [English example](assets/profiles/en/) · [中文示例](assets/profiles/cn/) · [MIT license](LICENSE)

Build editable Word manuscripts for economics and finance, plot event studies, and check that tables and figures match the supplied results. Run the Python scripts directly, load the editorial [skill](SKILL.md), or connect a local MCP client.

![Simulated bond spread changes around a disclosure rule. The omitted year is marked by an open circle.](assets/profiles/en/event.png)

*Illustration with simulated data. The vertical lines show pointwise intervals. The open circle marks the reference period.*

## Build your first manuscript

Use Python 3.10 or later. The package versions in this release were tested with Python 3.13. Run these commands in a fresh checkout.

```sh
git clone https://github.com/Dylan-yzh/econ-finance-paper.git
cd econ-finance-paper
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Alternatively, replace `python` below with the full path to the environment's interpreter.

```sh
python -m pip install -r requirements.txt
python scripts/journal.py build assets/profiles/en/paper.json -o english.docx
python scripts/journal.py build assets/profiles/cn/paper.json -o chinese.docx
python scripts/journal.py check english.docx --spec assets/profiles/en/paper.json
python -I -B -X utf8 scripts/smoke.py
```

Choose a fresh output name on each run. Both editions use the same simulated issuer panel and estimates. The examples include a native Word table and equation, three embedded figures and a separate mind map. Local fonts and layout engines can change line breaks. Inspect the rendered file before submission.

## Work with your own results

1. Copy an entire [example folder](assets/profiles/) into a separate project directory. Keep the relative paths to its images intact.
2. Replace the text, references and displayed values in `paper.json`. Use strings for cells so that signs, trailing zeros and confidence intervals survive unchanged. Keep a record of each estimate's units, sample, clustering and reference period.
3. Edit the chart inputs, then regenerate the SVGs. Export the revised figures as PNGs at their final print size before rebuilding the Word manuscript. The builder embeds raster images and does not recalculate tables or infer estimates from a plot.
4. Run `check` with `--spec`. It compares table cells, embedded image bytes, captions and notes. It does not validate statistical identification, body text, citations or pagination.

The plotting script uses the standard library. For example, from the repository root run

```sh
python scripts/figures.py event assets/profiles/en/event.csv --base=-1 --xlabel "Years relative to adoption" --ylabel "Spread change (bp)" -o event.svg
python scripts/figures.py diagram assets/profiles/en/mechanism.json -o mechanism.svg
```

![Two possible channels linking disclosure to bond spreads in the simulated example](assets/profiles/en/mechanism.png)

The [English style notes](assets/profiles/en/style.md) distinguish an author's submission requirements from choices observed in print. Browse the [international index](references/journals-en.csv) or [Chinese index](references/journals-cn.csv). For searchable offline copies, open `docs/index-en.html` or `docs/index-cn.html` locally. The 36 records cover 18 journals. Check current author guidelines for your target journal.

## Local MCP server

Create a separate, trusted directory for the manuscripts. Replace all three absolute paths in this example with your virtual environment's interpreter, the server script and the project directory. Use the corresponding format in your client.

```json
{
  "mcpServers": {
    "econ-finance-paper": {
      "command": "/path/to/econ-finance-paper/.venv/bin/python",
      "args": ["-I", "-B", "-X", "utf8", "/path/to/econ-finance-paper/scripts/server.py", "--workspace", "/path/to/manuscripts"]
    }
  }
}
```

The server uses stdio. Its file arguments are relative to the configured workspace, which may differ from the editor's open project. Only use it with files you trust. These path checks do not provide OS-level isolation. The server does not need a network connection. Your client may send tool arguments and responses to a model provider.

| Tool | Example input |
| --- | --- |
| `create_en_paper` | `{"folder":"Example-EN"}` |
| `create_cn_paper` | `{"folder":"Example-CN"}` |
| `find_evidence` | `{"profile":"en","query":"Energy Policy","limit":3}` |
| `draw_event` | `{"source":"Example-EN/event.csv","output":"event.svg","xlabel":"Year","ylabel":"Spread change (bp)"}` |
| `draw_diagram` | `{"source":"Example-EN/flow.json","output":"flow.svg"}` |
| `build_paper` | `{"source":"Example-EN/paper.json","output":"draft.docx"}` |
| `check_paper` | `{"source":"draft.docx","spec":"Example-EN/paper.json"}` |

Both creation tools write synthetic examples. They do not translate or estimate a user's paper. The smoke test exercises all seven tools in a temporary directory, including refusal to overwrite existing files and detection of altered table entries.

## License and sources

Copyright (c) 2026 Dylan-yzh. Original code, templates and documentation are available under the [MIT License](LICENSE). Referenced journal articles, guidelines, trademarks and external dependencies remain subject to their respective owners' rights and licenses. The repository includes source links and original observations, without publisher PDFs or proprietary research datasets.
