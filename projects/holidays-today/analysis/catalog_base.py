"""Shared helper for the hand-written holiday catalogue."""
CATALOG = []

def H(id, name, emoji, kind, rule, where, story, today, fact=None, days=1, alt=None, tradition=None, note=None):
    """One holiday. kind is the broad group shown as a filter; where is who celebrates it;
    story is the origin (paragraphs split by a blank line); today is how it is marked now."""
    CATALOG.append(dict(id=id, name=name, emoji=emoji, kind=kind, rule=rule if isinstance(rule, list) else [rule],
                        where=where, story=story.strip(), today=today.strip(), fact=fact, days=days,
                        alt=alt, tradition=tradition, note=note))
