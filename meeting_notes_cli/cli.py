"""CLI entry point for meeting-notes-local-llm-cli."""

from __future__ import annotations

import argparse
import json
import sys

from .llm import LLMClient
from .parser import ActionItem, MeetingSummary, parse_meeting_notes
from .output import format_json, format_markdown, write_outputs


def build_arg_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="meeting-notes-cli",
        description="Capture meeting notes and use local LLM to summarize key discussion points. Extract action items with owners and deadlines, and organize by project/team.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # summarize subcommand
    summarize = sub.add_parser("summarize", help="Summarize meeting notes and extract action items")
    summarize.add_argument("input", help="Path to input meeting notes text file")
    summarize.add_argument("--output", "-o", help="Path for Markdown output (default: stdout)")
    summarize.add_argument("--json", dest="json_output", help="Path for JSON output")
    summarize.add_argument("--project", default="", help="Project name for organization")
    summarize.add_argument("--team", default="", help="Team name for organization")
    summarize.add_argument("--model", default="", help="Override Ollama model")
    summarize.add_argument("--endpoint", default="", help="Override Ollama endpoint URL")

    return parser


def cmd_summarize(args: argparse.Namespace) -> None:
    """Handle the summarize command."""
    # Read input file
    try:
        with open(args.input, "r", encoding="utf-8") as f:
            raw_text = f.read()
    except FileNotFoundError:
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Build LLM client
    endpoint = args.endpoint or "http://localhost:11434"
    model = args.model or "llama3:8b"
    client = LLMClient(endpoint=endpoint, model=model)

    # Parse meeting notes using regex fallback first, then LLM
    summary = parse_meeting_notes(raw_text, project=args.project, team=args.team)

    # If a custom endpoint/model was provided, use LLM to regenerate
    if args.endpoint or args.model:
        system_prompt = """You are a meeting notes analyst. Summarize the key discussion points 
        and extract action items with owners and deadlines. Output JSON with keys: 
        "discussion_points" (array of strings), "action_items" (array of {owner, deadline, description, project}).
        """
        user_prompt = f"""Meeting notes:
{raw_text}

Project: {args.project}

Extract the summary as JSON."""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        try:
            llm_response = client.chat(messages)
            json_start = llm_response.find("{")
            json_end = llm_response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                import json as _json
                data = _json.loads(llm_response[json_start:json_end])
                from .parser import ActionItem as _AI
                summary.discussion_points = data.get("discussion_points", [])
                summary.action_items = [
                    _AI(
                        owner=item.get("owner", ""),
                        deadline=item.get("deadline"),
                        description=item.get("description", ""),
                        project=item.get("project", args.project),
                    )
                    for item in data.get("action_items", [])
                ]
        except Exception:
            pass  # Keep regex-based extraction

    # Write outputs
    write_outputs(summary, markdown_path=args.output, json_path=args.json_output)

    # Print Markdown to stdout if no output file specified
    if not args.output and not args.json_output:
        print(format_markdown(summary))


def main() -> None:
    """Main entry point."""
    parser = build_arg_parser()
    args = parser.parse_args()

    command = args.command
    if command == "summarize":
        cmd_summarize(args)
    else:
        parser.print_help()
        sys.exit(1)
