"""Sequence-completion chaining.

When a non-cycle sequence completes for a subscriber, we may want to enroll
them automatically in the next sequence in a narrative arc. Welcome (7-day,
ends in O+B+U pitch) → SOAP Opera (5-part story continuation) is the default.

Keep this tiny dict editable so operators can re-arrange the funnel without
touching the engine.
"""

from __future__ import annotations

# Map: slug-that-just-completed → slug-to-enroll-into-next.
# Add more chains here as you build out the funnel.
CHAINS: dict[str, str] = {
    "welcome-7day": "soap-opera-5",
}


def next_sequence(completed_slug: str) -> str | None:
    return CHAINS.get(completed_slug)
