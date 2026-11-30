"""
Similar past incidents for the LLM judge (TM-3).

When CS_MEMORY_ENABLED is true, the gray-zone path asks the incident memory
(`telemetry.memory.search_similar`, contract C1) for incidents like the one being judged, and the
LLM judge reads them in a <similar_incidents> block. The fallback judge never uses them, so its
behaviour does not change.

Any error, or a search slower than SEARCH_BUDGET_SECONDS, gives no memories: the judge then works
exactly as it does without memory. It never crashes the brain.
"""
from __future__ import annotations

import logging
import math
import threading
from typing import Callable, Iterable, Optional

log = logging.getLogger("brain.memory_hint")

# How long the judge waits for the memory search. A slower search gives no memories; the
# search thread is left to finish on its own (a daemon thread, so it never blocks shutdown).
SEARCH_BUDGET_SECONDS = 1.0
MAX_LINE_CHARS = 200    # one <similar_incidents> line
MAX_REASONS = 3         # detector reasons in the query
MAX_PROMPTS = 3         # distinct recent prompts in the query
MAX_PROMPT_CHARS = 160  # per prompt in the query

# Detector rule → the pattern the fallback judge gives it, in the fallback judge's order,
# so the pattern guess and the fallback verdict agree.
_RULE_PATTERNS = (
    ("loop_exact", "infinite_loop"),
    ("loop_semantic", "semantic_loop"),
    ("injection", "prompt_injection"),
    ("tool_cycle", "infinite_loop"),
    ("memory_high", "memory_leak"),
    ("memory_hard", "memory_leak"),
    ("token_spike", "token_spike"),
    ("token_rate_hard", "token_spike"),
)


def guess_pattern(rules: Iterable[str]) -> Optional[str]:
    """The pattern the detector signals point to, or None (then the search is not filtered)."""
    present = set(rules)
    return next((pattern for rule, pattern in _RULE_PATTERNS if rule in present), None)


def _one_line(value: object) -> str:
    """Text on one line, with every "<" replaced so nothing can open or close a tag."""
    return " ".join(str(value if value is not None else "").split()).replace("<", "‹")


def failing_tool(tools: list[dict]) -> str:
    """The tool of the most recent failed call, or ""."""
    for call in reversed(tools or []):
        if str(call.get("status")) == "error" and call.get("tool"):
            return str(call["tool"])
    return ""


def build_query(ctx) -> str:
    """
    The memory search text for one judge context: the pattern guess, the top detector reasons,
    the last few distinct prompts (trimmed) and the failing tool.
    """
    parts = []
    pattern = guess_pattern(ctx.finding.rules)
    if pattern:
        parts.append(pattern)
    parts.extend(_one_line(r) for r in ctx.finding.reasons[:MAX_REASONS] if str(r).strip())
    prompts: list[str] = []
    for item in reversed(ctx.prompts or []):
        text = _one_line(item.get("prompt", ""))[:MAX_PROMPT_CHARS]
        if text and text not in prompts:
            prompts.append(text)
        if len(prompts) == MAX_PROMPTS:
            break
    parts.extend(prompts)
    tool = failing_tool(ctx.tools)
    if tool:
        parts.append(f"failing tool {tool}")
    return "\n".join(parts)


def find_similar(ctx, cfg, *, exclude_doc_ids: Optional[Iterable[str]] = None,
                 search: Optional[Callable] = None,
                 budget_seconds: float = SEARCH_BUDGET_SECONDS) -> list:
    """
    Up to `cfg.memory_k` similar past incidents (MemoryMatch objects), or [] when memory is off,
    the query is empty, or the search fails or is too slow.

    `search` defaults to `telemetry.memory.search_similar`; the eval passes its own store.
    `exclude_doc_ids` keeps the incident being judged out of its own results.
    """
    if not getattr(cfg, "memory_enabled", False):
        return []
    k = max(0, int(getattr(cfg, "memory_k", 3) or 0))
    query = build_query(ctx)
    if k == 0 or not query:
        return []
    if search is None:
        try:
            from telemetry.memory import search_similar as search
        except Exception as exc:
            log.warning("incident memory is not available, judging without similar incidents: %s", exc)
            return []
    pattern = guess_pattern(ctx.finding.rules)
    exclude = set(exclude_doc_ids or ())
    result: list = []
    done = threading.Event()

    def run() -> None:
        try:
            result.append(list(search(query, k, pattern=pattern, exclude_doc_ids=exclude) or []))
        except Exception as exc:
            log.warning("memory search failed, judging without similar incidents: %s", exc)
        finally:
            done.set()

    threading.Thread(target=run, daemon=True, name="memory-search").start()
    if not done.wait(budget_seconds):
        log.warning("memory search took longer than %.0f ms, judging without similar incidents",
                    budget_seconds * 1000)
        return []
    return result[0][:k] if result else []


def format_line(match) -> str:
    """`[score 0.82] agent · pattern · fixed by: … · outcome: …`, at most MAX_LINE_CHARS."""
    doc = match.doc
    score = float(match.score) if isinstance(match.score, (int, float)) and math.isfinite(match.score) else 0.0
    head = f"[score {score:.2f}] {_one_line(doc.agent_id) or 'unknown agent'} · {_one_line(doc.pattern) or 'other'}"
    tail = f" · outcome: {_one_line(doc.outcome) or 'unknown'}"
    head, tail = head[:MAX_LINE_CHARS // 2], tail[:MAX_LINE_CHARS // 4]
    fix = _one_line(doc.fix) or "none recorded"
    room = MAX_LINE_CHARS - len(head) - len(tail) - len(" · fixed by: ")
    if len(fix) > room:
        fix = fix[:max(0, room - 1)] + "…"
    return f"{head} · fixed by: {fix}{tail}"


def format_block(matches: list, k: Optional[int] = None) -> str:
    """The <similar_incidents> block for the judge's user message, or "" when there are no matches."""
    lines = [format_line(m) for m in list(matches)[:k if k is not None else None]]
    if not lines:
        return ""
    return "<similar_incidents>\n" + "\n".join(lines) + "\n</similar_incidents>"
