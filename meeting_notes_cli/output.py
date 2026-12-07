"""Output formatting: Markdown and JSON for meeting summary results."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict

from .parser import ActionItem, MeetingSummary


def format_markdown(summary: MeetingSummary) -> str:
    """Format a MeetingSummary as Markdown."""
    lines: list[str] = []

    if summary.project:
        lines.append(f"# Meeting Summary — {summary.project}")
    if summary.team:
        lines.append(f"**Team:** {summary.team}")
    lines.append("")

    # Discussion points
    if summary.discussion_points:
        lines.append("## Discussion Points")
        for i, point in enumerate(summary.discussion_points, 1):
            lines.append(f"{i}. {point}")
        lines.append("")

    # Action items
    if summary.action_items:
        lines.append("## Action Items")
        for item in summary.action_items:
            line = f"- **Owner:** {item.owner}"
            if item.deadline:
                line += f" **Deadline:** {item.deadline}"
            line += f" **Task:** {item.description}"
            if item.project:
                line += f" **Project:** {item.project}"
            lines.append(line)
        lines.append("")

    return "\n".join(lines)


def format_json(summary: MeetingSummary) -> str:
    """Format a MeetingSummary as JSON."""
    data = {
        "discussion_points": summary.discussion_points,
        "action_items": [
            {
                "owner": item.owner,
                "deadline": item.deadline,
                "description": item.description,
                "project": item.project,
            }
            for item in summary.action_items
        ],
        "project": summary.project,
        "team": summary.team,
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


def write_outputs(summary: MeetingSummary, markdown_path: str | None = None, json_path: str | None = None) -> None:
    """Write summary to Markdown and/or JSON files."""
    if markdown_path:
        with open(markdown_path, "w", encoding="utf-8") as f:
            f.write(format_markdown(summary))
    if json_path:
        with open(json_path, "w", encoding="utf-8") as f:
            f.write(format_json(summary))