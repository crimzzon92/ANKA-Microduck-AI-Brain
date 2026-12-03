"""TRAINING EXAMPLES (2026-11-21, side part - off unless --save-examples is given).

Saves every request to the cloud brain together with its raw answer, so that later a dataset can be built to fine-tune
an open model (Qwen3.8 27B) as a local Anka. Use it with Qwen's OWN answers (--qwen27b): the Gemini API terms do not
allow using Gemini to develop models that compete with it.

    python run_anka.py --simulate --body --scenario varied --qwen27b --save-examples

Writes test_logs/training_data/examples_<run>.jsonl (one JSON line per request) and the camera pictures as JPG files in
test_logs/training_data/examples_<run>/. Nothing here changes what Anka thinks, feels or does, he never reads it, and
it never raises: if saving fails, Anka simply goes on.

Each line: n, t, run, kind (thought / reply / follow-up / night / wise / other), thread, model, thinking, max_tokens,
temperature, seconds, messages (role, content, images = file names), answer (the raw text from the brain).
The thought log (trace) rows get "examples": [n, ...] - the requests that led to that thought or answer - so a later
tool can label each example with what happened (tools/make_dataset.py, not built yet)."""
import base64
import json
import os
import threading
import time

from settings import SAVE_EXAMPLES, EXAMPLES_FILE, EXAMPLES_DIR

_lock = threading.Lock()
_count = [0]
_broken = [False]
_kind = threading.local()            # what this thread is asking right now (set by brain.ask_brain / follow_up)
_since_trace = {}                     # thread id -> example numbers since that thread's last trace row


def set_kind(kind):
    _kind.kind = kind


def take_for_trace():
    """The example numbers this thread made since its last trace row (and forget them)."""
    return _since_trace.pop(threading.get_ident(), [])


def save(messages, model, thinking, max_tokens, temperature, answer, seconds, night=False, wise=False):
    """One request and its raw answer -> one JSON line (+ the pictures as JPG files)."""
    if not SAVE_EXAMPLES or _broken[0]:
        return
    try:
        with _lock:
            _count[0] += 1
            n = _count[0]
        os.makedirs(EXAMPLES_DIR, exist_ok=True)
        msgs = []
        for i, m in enumerate(messages):
            content = m.get("content")
            item = {"role": m.get("role"), "content": content if isinstance(content, str) else str(content)}
            pics = []
            for j, b64 in enumerate(m.get("images") or []):
                name = f"{n:05d}_{i}_{j}.jpg"
                with open(os.path.join(EXAMPLES_DIR, name), "wb") as f:
                    f.write(base64.b64decode(b64))
                pics.append(name)
            if pics:
                item["images"] = pics
            if m.get("audio"):
                item["audio"] = True      # (the sound itself is not saved)
            msgs.append(item)
        kind = getattr(_kind, "kind", None) or "other"
        kind = "night" if night else ("wise-" + kind) if wise else kind
        row = {"n": n, "t": round(time.time(), 2), "run": os.path.basename(EXAMPLES_DIR).replace("examples_", ""),
               "kind": kind, "thread": threading.get_ident(), "model": model, "thinking": thinking,
               "max_tokens": max_tokens, "temperature": temperature, "seconds": round(seconds, 2),
               "messages": msgs, "answer": answer}
        with _lock:
            with open(EXAMPLES_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            _since_trace.setdefault(threading.get_ident(), []).append(n)
    except Exception as error:     # saving must never stop Anka
        _broken[0] = True
        print(f"(could not save training examples: {error} – going on without)")
