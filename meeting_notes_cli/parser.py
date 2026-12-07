import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ActionItem:
    """Represents a single action item extracted from meeting notes."""
    owner: str
    deadline: Optional[str] = None
    description: str = ""
    project: str = ""


@dataclass
class MeetingSummary:
    """Summary of a meeting with discussion points and action items."""
    discussion_points: List[str] = field(default_factory=list)
    action_items: List[ActionItem] = field(default_factory=list)
    project: str = ""
    team: str = ""


def _has_deadline_marker(text: str) -> bool:
    """Check if text contains a deadline marker."""
    lower = text.lower()
    return any(marker in lower for marker in ['by ', 'deadline', 'eod',
        'next monday', 'next tuesday', 'next wednesday', 'next thursday',
        'next friday', 'next saturday', 'next sunday'])


def _extract_deadline_text(text: str) -> Optional[str]:
    """Extract deadline string from text.

    Priority order:
    1. EOD (end of day)
    2. "by [day]" where day is a day-of-week (but NOT "by next [day]")
    3. "next [day]" patterns
    """
    # First check for EOD
    m = re.search(r'\bEOD\b', text, re.IGNORECASE)
    if m:
        return m.group(0)

    # Check for "by [day]" but NOT "by next [day]"
    m = re.search(r'(?<!next\s)by\s+(monday|tuesday|wednesday|thursday|friday|saturday)sunday\b', text, re.IGNORECASE)
    if m:
        return m.group(0)

    # Check for "next [day]" patterns
    m = re.search(r'next\s+(monday|tuesday|wednesday|thursday|friday|saturday)sunday\b', text, re.IGNORECASE)
    if m:
        return m.group(0)

    # Generic "by [word]" as last resort (but not "by next")
    m = re.search(r'\bby\s+(?!next\b)\w+', text, re.IGNORECASE)
    if m:
        return m.group(0)

    return None


def extract_action_items(text: str) -> list[ActionItem]:
    """Extract action items from raw meeting note text.

    Looks for "Action: Owner" lines.
    """
    items: list[ActionItem] = []

    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue

        # Look for "Action: Owner" - capture first word after Action:
        m = re.search(r'Action:\s*(\w+)', line, re.IGNORECASE)
        if m:
            owner = m.group(1)

            # Get description - text after the owner name
            idx = m.end()
            description = line[idx:].strip()

            # Try to extract deadline
            deadline = None
            if _has_deadline_marker(description):
                deadline = _extract_deadline_text(description)
                if deadline:
                    # Remove the deadline from description, clean up
                    description = description.replace(deadline, '').strip()
                    # Clean up double spaces
                    description = re.sub(r'\s+', ' ', description).strip()

            items.append(ActionItem(owner=owner, deadline=deadline, description=description))

    # Deduplicate: merge items with same owner
    seen: set[str] = set()
    deduped: list[ActionItem] = []
    for item in items:
        key = item.owner.lower()
        if key in seen:
            for existing in deduped:
                if existing.owner.lower() == key:
                    if not existing.deadline and item.deadline:
                        existing.deadline = item.deadline
                    existing.description = f"{existing.description} {item.description}".strip()
                    break
        else:
            seen.add(key)
            deduped.append(item)

    return deduped


def parse_meeting_notes(text: str, project: str = "", team: str = "") -> MeetingSummary:
    """Parse raw meeting note text into a structured MeetingSummary."""
    action_items = extract_action_items(text)

    # Extract discussion points (lines not containing action item markers)
    # Filter out lines that are clearly action items or contain deadline markers
    discussion_points: list[str] = []
    for line in text.split('\n'):
        lower = line.strip().lower()
        # Skip lines that are action items
        if 'action:' in lower:
            continue
        # Skip lines starting with "Action:" marker
        if line.strip().lower().startswith('action:'):
            continue
        # Skip lines containing standalone "by " that are likely deadline markers
        has_deadline_context = any(
            kw in lower for kw in ['by friday', 'by monday', 'by tuesday', 'by wednesday',
                                   'by thursday', 'by friday', 'by saturday', 'by sunday',
                                   'by eod', 'by eod'])
        if has_deadline_context:
            continue
        # Skip very short lines
        if len(line.strip()) < 10:
            continue
        # Skip lines that are just "Discussion:" heading
        if line.strip().lower().startswith('discussion:'):
            continue
        discussion_points.append(line.strip())

    return MeetingSummary(
        discussion_points=discussion_points[:5],
        action_items=action_items,
        project=project,
        team=team,
    )