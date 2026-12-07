# meeting-notes-local-llm-cli

Python CLI that captures meeting notes and uses local LLM (Ollama) to summarize key discussion points, extract action items with owners and deadlines, and organize by project/team. Outputs Markdown/JSON. Configurable OpenAI-compatible endpoints. No external data sent by default.

MIT License - Copyright (c) 2026 Asdale Dynamics, LLC

## Usage

```bash
# Install
pip install -e .

# Basic usage - summarize meeting notes using Ollama
meeting-notes-cli summarize notes.txt --output summary.md --json output.json

# Summarize with custom model and project tag
meeting-notes-cli summarize notes.txt --model llama3:8b --project "ASDALE DYNAMICS" --output report.md

# Use OpenAI-compatible endpoint
meeting-notes-cli summarize notes.txt --endpoint http://localhost:1234/v1 --model gpt-3.5-turbo
```

## Features

- **Local-first**: Uses Ollama by default; no data leaves your machine
- **OpenAI-compatible endpoints**: Configurable endpoint for flexibility
- **Action item extraction**: Pulls out owners, deadlines, and task descriptions
- **Project/team organization**: Tag output by project and team
- **Dual output**: Markdown for humans, JSON for programmatic use
- **MIT licensed**: No vendor lock-in, free to use and modify

## Configuration

Default Ollama endpoint: `http://localhost:11434`
Default model: `llama3:8b`

Set `OLLAMA_ENDPOINT` and `OLLAMA_MODEL` environment variables or use `--endpoint` and `--model` flags.

## Who this is for

Dylan Asdale / Asdale Dynamics, LLC - small business owners, team leads,
healthcare workers who need local-first meeting note processing without
sending data to third-party cloud services.