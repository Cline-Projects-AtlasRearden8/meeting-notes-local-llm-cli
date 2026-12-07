import json
import pytest
from meeting_notes_cli.parser import ActionItem, MeetingSummary, extract_action_items, parse_meeting_notes
from meeting_notes_cli.output import format_json, format_markdown

SAMPLE_NOTES = """Project kickoff meeting for ASDALE DYNAMICS.

Discussion: We discussed the Q4 goals, roadmap for the AI manual project, and the KDP publishing schedule.

Action: Alice will finalize the AI manual outline by Friday.
Action: Bob will set up the Ollama server by EOD Thursday.
Action: Carol will contact eBay resellers about the marketing push by next Monday.
"""

SAMPLE_NOTES_WITH_DEADLINES = """Sprint planning meeting.

Discussion: Capacity planning for the MCP server project. Reviewed bandwidth limitations.

Action: Alice will finalize the AI manual outline by Friday, Dec 13.
Action: Bob will set up the Ollama server by EOD Thursday, Dec 12.
Action: Carol will contact eBay resellers about the marketing push.
"""


def test_extract_action_items_basic():
    items = extract_action_items(SAMPLE_NOTES)
    assert len(items) >= 1
    assert any(item.owner == "Alice" for item in items)
    assert any(item.owner == "Bob" for item in items)
    assert any(item.owner == "Carol" for item in items)

def test_action_item_has_owner():
    items = extract_action_items(SAMPLE_NOTES)
    for item in items:
        assert item.owner != "", f"Expected non-empty owner, got: {item}"

def test_parse_meeting_notes_creates_summary():
    summary = parse_meeting_notes(SAMPLE_NOTES, project="ASDALE DYNAMICS", team="Operations")
    assert isinstance(summary, MeetingSummary)
    assert summary.project == "ASDALE DYNAMICS"
    assert summary.team == "Operations"

def test_format_markdown():
    items = [ActionItem(owner="Alice", deadline="Friday", description="Finalize outline")]
    summary = MeetingSummary(discussion_points=["Key discussion"], action_items=items, project="Test Project")
    md = format_markdown(summary)
    assert "# Meeting Summary" in md
    assert "Test Project" in md
    assert "Alice" in md

def test_format_json():
    items = [ActionItem(owner="Alice", deadline="Friday", description="Finalize outline")]
    summary = MeetingSummary(discussion_points=["Key discussion"], action_items=items, project="Test Project")
    json_str = format_json(summary)
    data = json.loads(json_str)
    assert data["project"] == "Test Project"
    assert len(data["action_items"]) == 1
    assert data["action_items"][0]["owner"] == "Alice"

def test_action_item_creation():
    item1 = ActionItem(owner="Alice")
    assert item1.owner == "Alice"
    assert item1.deadline is None
    assert item1.description == ""

    item2 = ActionItem(owner="Bob", deadline="Dec 13", description="Finalize outline")
    assert item2.owner == "Bob"
    assert item2.deadline == "Dec 13"
    assert item2.description == "Finalize outline"

def test_sample_notes_with_deadlines():
    summary = parse_meeting_notes(SAMPLE_NOTES_WITH_DEADLINES, project="MCP Project", team="Engineering")
    assert summary.project == "MCP Project"
    assert summary.team == "Engineering"
    assert len(summary.action_items) >= 1
    item_deadlines = [item.deadline for item in summary.action_items if item.deadline]
    assert len(item_deadlines) >= 1