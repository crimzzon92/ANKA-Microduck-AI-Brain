"""HOW THE WORLD WORKS (2026-11-23, the author): a small part of the system text with plain common sense about the world -
written as things he KNOWS, never as orders. The body/senses give the facts of the moment ("Nobody else is here right
now."), this gives how things usually work, and the LLM decides. Start small, add one fact at a time, test each.
Grouped by topic (a heading per topic, shown to Anka too); a topic with no facts is left out."""

from settings import LONELY_FACT_ON, ALONE_CALM, SEEN_FACT

TOPICS = {
    "Talking and being alone": [
        # 1 (2026-11-23): why we talk
        "Talking out loud is mostly for others to hear. When nobody is around, most of your thinking happens quietly "
        "inside your head – now and then something slips out loud.",
        # 2 (2026-11-23, TEST --lonely-fact): missing someone grows slowly + real loneliness may make you talk
        ("Missing someone grows slowly – a short while alone is fine, and people who go out usually come back. "
         "When you do feel really lonely, saying something out loud to yourself or to a toy can make the quiet "
         "feel less empty.") if LONELY_FACT_ON else None,
        # 3 (2026-11-24, TEST --alone-calm): alone is not lonely (he raised loneliness himself in almost every thought)
        "Being alone is not the same as being lonely - you can enjoy time by yourself, playing and exploring."
        if ALONE_CALM else None,
        # 4 (2026-11-26, TEST --seen-fact): what you do is seen, so it is seldom said (sock days: ~half his lines were
        #   running commentary, "I am walking over to it now.")
        "People nearby can usually see what you are doing, so it is seldom said out loud." if SEEN_FACT else None,
    ],
    "Things around you": [],   # (later)
    "People": [],              # (later)
}


def world_text():
    """The part for the system text: a heading per topic that has facts (empty if none)."""
    parts = []
    for topic, facts in TOPICS.items():
        facts = [f for f in facts if f]
        if facts:
            parts.append(f"{topic}:\n- " + "\n- ".join(facts))
    if not parts:
        return ""
    return "\n\nHow the world works (things you simply know, like any living creature):\n\n" + "\n\n".join(parts)
