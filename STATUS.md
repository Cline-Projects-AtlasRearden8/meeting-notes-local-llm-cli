# Status: meeting-notes-local-llm-cli

A Python CLI tool that captures meeting notes and uses local LLM (Ollama) to:
- Summarize key discussion points
- Extract action items with owners and deadlines
- Organize output by project/team

Output formats: Markdown and JSON.
Configuration: Configurable OpenAI-compatible endpoints, Ollama support by default.

## What was built

- Python package `meeting-notes-local-llm-cli` (v0.1.0)
- CLI command `meeting-notes-cli` with `summarize` subcommand
- LLM client supporting Ollama and OpenAI-compatible endpoints
- Parser for extracting action items and discussion points from meeting notes
- Output formatting in Markdown and JSON
- Configuration via environment variables and CLI flags

## How to run it

### Installation

```bash
pip install -e .
```

### Basic usage

```bash
meeting-notes-cli summarize notes.txt
```

### With project and team tagging

```bash
meeting-notes-cli summarize notes.txt --project "ASDALE DYNAMICS" --team "Operations"
```

### With custom Ollama model

```bash
meeting-notes-cli summarize notes.txt --model llama3:8b
```

### Using OpenAI-compatible endpoint

```bash
meeting-notes-cli summarize notes.txt --endpoint http://localhost:1234/v1 --model gpt-3.5-turbo
```

### Verification results

- All 7 pytest tests pass offline
- CLI generates Markdown output correctly
- CLI generates JSON output correctly
- Action items extracted: owners, deadlines, descriptions

## Known gaps

- Deadline extraction could be more precise (e.g., "by Friday" vs "Friday")
- Discussion points extraction is basic (line-filtering approach)
- No Ollama model integration tested in this environment (uses regex fallback)
- CLI requires local Ollama installation for LLM-based parsing
- Trailing punctuation may remain in descriptions after deadline removal

## License

MIT License - Copyright (c) 2026 Asdale Dynamics, LLC