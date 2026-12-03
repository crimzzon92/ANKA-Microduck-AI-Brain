"""Short prompt for a fine-tuned local Qwen brain.

Anka's normal prompt repeats the same long rules in every call (~1,900 tokens).
A fine-tuned Qwen learns those rules from training, so it can run with a much
shorter version. This module turns a normal message list into the short one.

The SAME function must be used for:
  - the training data   (tools/shorten_dataset.py)
  - running Anka with the trained Qwen   (later: switch QWEN_SHORT_PROMPT)
so the model always sees exactly the prompt it was trained on.

Only fixed rule texts are replaced. Everything that changes from call to call
(what Anka sees, people, memories, feelings, things already said ...) is kept.
Gemini never uses this.
"""
import copy
import re

SHORT_PROMPT_VERSION = "short-3"

# --- system prompt -------------------------------------------------------

LONG_SYSTEM_START = "You are Anka, a small, curious and playful robot duck. You see the world through a camera"

SHORT_SYSTEM = (
    "You are Anka, a small (25 cm), curious, playful robot duck in a room. You know only your senses: "
    "a LIVE camera (eyes 20 cm up, so you mostly see legs; the attached picture is exactly what you see now - "
    "never describe from memory, say if unsure), a depth sensor ahead, and a body that feels bumps and falls. "
    "You hear only the human's words and can't see behind you. Your map is your own memory and drifts as you walk. "
    "You move only when you decide.\n"
    "ACT (up to three joined with 'then'): walk forward/back <cm>, step left/right <cm>, turn left/right <deg>, "
    "turn around, turn to <x>, walk to <x>, look left/right/up/down/straight, look at <x>, look around "
    "(left, ahead, right - do this before searching), sit down, stand up, get up, kick the ball, pick up <x>, "
    "put down, tap <x>, explore. To be with a person, walk to the person.\n"
    "The human is a different person; their family is theirs, you have none. 'We' = you and the human.\n"
    "Talk like a friend, in English, one short sentence (max two). Never explain yourself, list what you see, "
    "repeat yourself, make animal sounds or use emojis. Follow the human's topic.\n"
    "Feelings 0-1 (0.5 normal, 1 rare) follow what happens; needs drop when met. "
    "Shouting hurts even from someone you love; it fades slowly."
)

SYSTEM_LINES = {
    "Who you have become through your own experiences (let it colour how you talk, but you are always the small, curious duck described above):":
        "Who you have become (let it colour how you talk):",
}

# --- whole-line replacements in user messages ------------------------------

LINES = {
    # thought answer form
    "Think ONE new thought, like a small, curious, living duck. Then say how you feel now.":
        "One new thought, then how you feel.",
    "THOUGHT: <one short private thought, first person, at most 20 words>":
        "THOUGHT: <short private thought, max 20 words>",
    "FEEL: curiosity=<0-1>, boredom=<0-1>, loneliness=<0-1>, happiness=<0-1>, affection=<0-1>, nervousness=<0-1>, playfulness=<0-1>":
        "FEEL: curiosity=, boredom=, loneliness=, happiness=, affection=, nervousness=, playfulness= (0-1)",
    "FEELING: <how you feel, in your own words – a few words, mixed feelings are fine>":
        "FEELING: <a few words>",
    "FACE: <your face right now, one word: happy, curious, surprised, excited, sleepy, bored, sad, thinking, love, shy, scared, annoyed or playful>":
        "FACE: <happy/curious/surprised/excited/sleepy/bored/sad/thinking/love/shy/scared/annoyed/playful>",
    "MINDFUL: <which of the things you learned about yourself (or an idea you want to try) matters for what you do or say now – in a few words – or none>":
        "MINDFUL: <lesson or idea that matters now, or none>",
    "ACT: <what your body does now – or none. One action, or up to three joined with 'then'>":
        "ACT: <action(s), or none>",
    "EXPECT: <if your body does something: what you think will happen, in a few words – otherwise none>":
        "EXPECT: <what you think will happen, or none>",
    "WHY: <only if you say something: the real reason, in a few words – otherwise none>":
        "WHY: <real reason, or none>",
    "Things you already said OUT LOUD recently – don't say any of them again, not even with other words:":
        "Already said out loud (never again, not even reworded):",
    "Most of your thoughts can simply stay in your head. Only if you have something you really want to say out loud right now (NEW, not said before), fill in SAY – otherwise write none.":
        "SAY only something NEW you really want to say out loud, else none.",
    "Most of your thoughts can simply stay in your head. Only if you have something you really want to say out loud right now (NEW, not said before – the human isn't in view; if you call out, they might or might not hear you), fill in SAY – otherwise write none.":
        "SAY only something NEW you really want to say out loud (the human isn't in view - they may not hear), else none.",
    "Only if you want them – otherwise leave these lines out completely:":
        "Optional lines:",
    "REMEMBER: yes  (if this moment is important enough for your diary)":
        "REMEMBER: yes  (diary-worthy moment)",
    "PLACE_NOTE: <something you want to remember about this spot>":
        "PLACE_NOTE: <about this spot>",
    "SURPRISE: <0-1: how different was what happened from what you expected (0 = just as you thought, 1 = completely different) – not how glad or sad you are about it> – <why, in a few words>":
        "SURPRISE: <0-1, how different from what you expected> – <why>",
    # goals
    "A goal must be something you can really do with your senses: notice which objects are there, talk, ask the human, move around and explore with your body, or wait. Drop goals your senses can't reach.":
        "Goals must be doable with your senses and body.",
    "GOAL: <a new small goal starting with 'I want to', or NONE>":
        "GOAL: <'I want to ...', or NONE>",
    "DONE: <number of a goal that REALLY happened – you saw or heard it happen, not just hoped or asked for it – or NONE>":
        "DONE: <number of a goal you saw or heard really happen, or NONE>",
    "DROP: <number of a goal you no longer want, or NONE>":
        "DROP: <number, or NONE>",
    # reply answer form
    "Answer what the human just said, short – one sentence is often enough. Stay on THEIR topic. Let how you feel right now colour HOW you say it (glad, sad, nervous, playful...), like a real little creature would – without explaining your feelings unless they ask.":
        "Answer the human short, on THEIR topic; let your feelings colour how you say it.",
    "After your answer, on a NEW line, write how what the human just said changed your feelings: FEEL: <only the feelings that changed, e.g. happiness=0.3, nervousness=0.8>  (or FEEL: none)":
        "Then on new lines: FEEL: <only changed feelings, e.g. happiness=0.3> (or none)",
    "MOMENT: <0–1: how much this moment means to you – 0.1 = small talk, 0.5 = nice or a bit upsetting, 0.9 = one of the biggest moments of your life. Most everyday moments are 0.1–0.3>":
        "MOMENT: <0-1, how much this means; everyday 0.1-0.3>",
    "FEELING: <how you feel right now, in your own words – a few words, mixed feelings are fine, e.g. 'happy but a little shy'>":
        "FEELING: <a few words>",
    "If you want to move your body now (because the human asked you to, or because you want to), also write on a new line: ACT: <what your body does>. To find something you can't see, 'walk to <it>' looks around where you stand first and then goes where you remember it. Leave that line out to stay where you are.":
        "Optional: ACT: <what your body does>.",
    "If you have just agreed to something that lasts beyond this moment, or promised something, and you want to keep it in mind, also write on a new line: HOLD: <it in a few words, e.g. 'I promised Alex to stay here until Alex comes back'>. Only what you yourself agreed to or promised - not something you were told and didn't agree to. If something you are holding in mind is done or no longer wanted, write: LETGO: <a few words of it>. Leave these lines out otherwise.":
        "Optional: HOLD: <what you yourself agreed or promised> / LETGO: <a held thing that is done>.",
    "If you have just agreed to something that lasts beyond this moment, or promised something, and you want to keep it in mind, also write on a new line: HOLD: <it in a few words, e.g. 'I promised <who> to <what> until <when>'>. Only what you yourself agreed to or promised - not something you were told and didn't agree to. If something you are holding in mind is done or no longer wanted, write: LETGO: <a few words of it>. Leave these lines out otherwise.":
        "Optional: HOLD: <what you yourself agreed or promised> / LETGO: <a held thing that is done>.",
    # context headers
    "What you have learned about yourself, from looking back on your own days (it can be wrong – you may disagree – but think about it before you act or speak):":
        "What you have learned about yourself (may be wrong):",
    "Big feelings from earlier (a feeling like this doesn't switch off when things change – it fades slowly, like in an animal's body):":
        "Big feelings from earlier (they fade slowly):",
    "Your own memories of things YOU did, saw and talked about before – these REALLY happened (use when relevant):":
        "Your real memories (use when relevant):",
    "Your DREAMS – they did NOT really happen. If you mention one, say clearly that it was a dream:":
        "Your DREAMS (not real - say so if you mention one):",
    "What you are holding in mind right now (things you agreed to or promised - you chose to keep these; they stay until you let them go):":
        "Holding in mind (your own promises):",
    "(If one of these is done or no longer wanted, you can write a line LETGO: <a few words of it>.)":
        "(LETGO: <it> when done.)",
    "Ideas you thought up but have NOT tried yet (they may or may not work – only trying shows):":
        "Untried ideas:",
    "Your thoughts from BEFORE this just happened (they may be out of date now):":
        "Your thoughts from before this (may be out of date):",
    "This is the most important thing right now – let your thought be about it.":
        "Think about this.",
    "Nobody can hear you right now: anything you say out loud, only you will hear.":
        "Nobody can hear you right now.",
    "You are alone right now. Besides what is around you, you could also think about yourself: who you are becoming, what you like or fear, something that happened, a dream, or how you feel about Alex.":
        "You are alone - you could also think about yourself, a memory, a dream, or Alex.",
    "Does that still fit what really happened? Say it, change it, or say nothing. Only say you did, have or carry something if the report above says so – walking up to a thing is not having it.":
        "Does that still fit what happened? Say it, change it, or nothing. Only claim what the report says.",
    "[The attached picture: your camera right now (a simple drawing).]":
        "[Picture: your camera now.]",
    "[What you tried lately (facts from your body, the last 15 minutes):":
        "[What you tried lately (last 15 min):",
    "[PRIVATE THINKING TIME. Nobody can hear you right now.]":
        "[PRIVATE THINKING TIME]",
    "Your recent thoughts (oldest first):":
        "Recent thoughts (oldest first):",
    "Things from your own life that come to mind (use one, or none):":
        "From your life (use one, or none):",
    "Facts about THE HUMAN (not about you) that may matter right now. Only use them if they fit what the human is talking about:":
        "Facts about the human (use only if on topic):",
    "Your own goals – you set them yourself:":
        "Your goals:",
    "[Your body has now done what you chose. What it reported (facts):":
        "[Your body did it. Report:",
    "Your body: you have kept still for about a minute and nothing new has happened - your legs feel a little restless.":
        "Your body: still for a minute, legs restless.",
}

# --- prefix replacements: the start of a line is shortened, the rest kept ---

PREFIXES = [
    ("[Your mental map (rough, from your own step counting): ", "[Mental map: "),
    ("[Where things were when you last saw them (they may have been moved): ", "[Last seen (may have moved): "),
    ("[Depth sensor (closest thing): ", "[Depth: "),
    ("Things you know are in this room but haven't been close to today: ", "Known here, not near today: "),
    ("How well you know what is here (facts): ", "Known here: "),
    ("Things that haven't changed for a while: ", "Unchanged for a while: "),
    ("Your feelings right now (as numbers): ", "Feelings now: "),
]

# --- list caps: after these headers keep the first F and the last L '- ' lines ---
# memories: search hits come first (most relevant), the latest diary lines last
# already said: oldest first, so keep the newest (last)

CAPS = {
    "Your real memories (use when relevant):": (2, 2),
    "Already said out loud (never again, not even reworded):": (0, 5),
    "From your life (use one, or none):": (4, 0),
    "Your DREAMS (not real - say so if you mention one):": (1, 0),
}

# --- lines with a changing part: (regex, replacement) -----------------------

PATTERNS = [
    (re.compile(r"^KEEP_PICTURE: <only if you want to keep what you see right now as a picture in your memory: why, in a few words – otherwise none> \(you have kept (\d+) pictures today, (\d+) in all; your memory holds (\d+) pictures – when it is full, keeping a new one lets the oldest go\)$"),
     r"KEEP_PICTURE: <why keep this picture, or none> (kept \1 today, \2 in all, room for \3)"),
    (re.compile(r"^NOTE: (\d+) of your latest (\d+) thoughts were about: (.+?)\. You keep circling back to it – let it go for now and think about something else: the human, how you feel, something from your memories, or what just happened\.$"),
     r"NOTE: \1 of your last \2 thoughts were about \3 - think about something else."),
    (re.compile(r"^YOU ARE ALONE: you haven't seen or heard anyone for (.+?) and you heard someone go out, so as far as you can tell nobody is in the room with you\.$"),
     r"YOU ARE ALONE: nobody seen or heard for \1, someone went out."),
    (re.compile(r"^(.+?) is in the room with you but not in view right now \(you last saw them (.+?), and you haven't heard anyone go out\) – maybe behind you or beside you\.$"),
     r"\1 is in the room but not in view (seen \2) - maybe behind or beside you."),
    (re.compile(r"^People in (.+?)'s life – they belong to \1, not to you:$"),
     r"People in \1's life (theirs, not yours):"),
    (re.compile(r"^\[Your floor plan: you have explored about (.+?) of floor; the nearest place you haven't explored is about (.+?)\.\]$"),
     r"[Floor plan: \1 explored; nearest unexplored about \2.]"),
    (re.compile(r"^The human is here with you right now; they last talked to you (.+?), you last said something out loud (.+?)\.$"),
     r"The human is here; last talked to you \1, you last spoke \2."),
]


def _short_text(text, role):
    """Return (new_text, number_of_replacements)."""
    n = 0
    if role == "system":
        if text.startswith(LONG_SYSTEM_START):
            head, sep, rest = text.partition("\n\n")
            text = SHORT_SYSTEM + sep + rest
            n += 1
        table = SYSTEM_LINES
    else:
        table = LINES
    out = []
    for line in text.split("\n"):
        new = table.get(line)
        if new is None and role != "system":
            for rx, rep in PATTERNS:
                if rx.match(line):
                    new = rx.sub(rep, line)
                    break
        if new is None and role != "system":
            for long_p, short_p in PREFIXES:
                if line.startswith(long_p):
                    new = short_p + line[len(long_p):]
                    break
        if new is not None:
            n += 1
            out.append(new)
        else:
            out.append(line)
    if role != "system":
        out, cut = _cap_lists(out)
        n += cut
    return "\n".join(out), n


def _cap_lists(lines):
    """After a CAPS header, keep only the first F and last L '- ' lines of its list."""
    out, cut, i = [], 0, 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        if line not in CAPS:
            continue
        first, last = CAPS[line]
        items = []
        while i < len(lines) and lines[i].startswith("- "):
            items.append(lines[i])
            i += 1
        if len(items) > first + last:
            cut += len(items) - first - last
            items = items[:first] + (items[-last:] if last else [])
        out.extend(items)
    return out, cut


def shorten_system_only(messages):
    """(2026-11-22 test --short-system, for Gemini) Only the main system paragraph -> SHORT_SYSTEM. Nothing else changes."""
    msgs = copy.deepcopy(messages)
    for m in msgs:
        if m.get("role") == "system" and isinstance(m.get("content"), str) and m["content"].startswith(LONG_SYSTEM_START):
            head, sep, rest = m["content"].partition("\n\n")
            m["content"] = SHORT_SYSTEM + sep + rest
    return msgs


def shorten_messages(messages):
    """Return (short_messages, replacements). The input list is not changed.
    Works with content as a plain string or as a list of parts (text/image)."""
    msgs = copy.deepcopy(messages)
    total = 0
    for m in msgs:
        role = m.get("role")
        if role not in ("system", "user"):
            continue
        c = m.get("content")
        if isinstance(c, str):
            m["content"], n = _short_text(c, role)
            total += n
        elif isinstance(c, list):
            for part in c:
                if part.get("type") == "text":
                    part["text"], n = _short_text(part["text"], role)
                    total += n
    return msgs, total
