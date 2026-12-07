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
    """Extract deadline string from text."""
    for pattern in [r'\bby\s+\w+', r'EOD', r'next \w+day']:
        m = re.search(pattern, text, re.IGNORECASE)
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
        m = re.search(r'Action: (\w+)', line, re.IGNORECASE)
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
                    description = description.replace(deadline, '').strip()
            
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
            seen.add(key)
        else:
            seen.add(key)
            deduped.append(item)
    
    return deduped


def parse_meeting_notes(text: str, project: str = "", team: str = "") -> MeetingSummary:
    """Parse raw meeting note text into a structured MeetingSummary."""
    action_items = extract_action_items(text)
    
    # Extract discussion points (lines not containing action item markers)
    discussion_points: list[str] = []
    for line in text.split('\n'):
        lower = line.strip().lower()
        if not any(marker in lower for marker in ["action:", "by ", "to ", "deadline"]):
            if len(line.strip()) > 15:
                discussion_points.append(line.strip())
    
    return MeetingSummary(
        discussion_points=discussion_points[:5],
        action_items=action_items,
        project=project,
        team=team,
    )
