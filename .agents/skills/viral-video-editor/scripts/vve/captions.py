"""Caption grouping and keyword selection for word-timed captions (dc-01 and friends).

Rules adapted from the open-source ghost-editor skill (MIT; studied, not vendored — see
THIRD_PARTY.md and docs/OTHER_REFERENCES.md);
this is an independent Python implementation:
  * paginate — split the transcript into caption groups: at most `max_words` words / `max_chars`
    characters, always at a sentence end, at a clause comma once the group is long enough, at a
    pause longer than `gap` seconds, and never leaving a short tail word ("a", "to", "the") alone
    at the end of a group.
  * keyword_score — a cheap, language-aware importance score for picking ONE keyword per group
    when the user did not mark any: long content words win, numbers and sentence-final words get a
    bonus, stop words and 1–2 letter words never qualify.
  * balanced_split — for two-line groups, choose the split that leaves the two lines most even.
"""
from __future__ import annotations

import re
import unicodedata

STOP = set("""a an the and or but if of to in on at by for with from as is are was were be been being it its it's this that these those i
i'm you he she we they me my your our their them him her us do does did don't not no so just really very like actually basically literally
then than there here what which who whom how when where why can could would should will shall may might must have has had get got am im
yeah okay ok""".split())
HINDI_STOP = set("और या लेकिन यह वह ये वे में को से की का के है हैं था थे थी भी तो ही नहीं कि जो वरना फिर भर यहाँ वहाँ अपने मुझे हमें तुम्हें".split())
_SENT_END = re.compile(r"[.!?…]+$")
_CLAUSE = re.compile(r"[,;:]+$")


def core_of(text: str) -> str:
    t = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"[^\w%$€₹'-]", "", t, flags=re.UNICODE)


def _disp(w: dict) -> str:
    return str(w.get("w", w.get("text", "")))


def keyword_score(text: str, i: int, all_texts: list[str]) -> float:
    core = core_of(text)
    letters = core.replace("-", "")
    if not core or core in STOP or core in HINDI_STOP or len(letters) <= 2:
        return -1.0
    s = float(min(len(letters), 12))
    if re.search(r"\d", core):
        s += 4
    if _SENT_END.search(text):
        s += 4
    elif _CLAUSE.search(text):
        s += 0.5
    if text[:1].isupper() and i > 0 and not _SENT_END.search(all_texts[i - 1]):
        s += 2  # a name in the middle of a sentence
    return s


def pick_keyword(group: list[dict], min_score: float = 6.5) -> int | None:
    """Index of the one keyword of a group, or None when no word qualifies."""
    texts = [_disp(w) for w in group]
    best, best_s = None, min_score
    for i, t in enumerate(texts):
        s = keyword_score(t, i, texts)
        if s >= best_s:
            best, best_s = i, s
    return best


def paginate(words: list[dict], max_words: int = 3, max_chars: int = 18, gap: float = 0.6,
             soft_break_min: int = 6, min_words: int = 1) -> list[list[dict]]:
    """Group timed words into caption chunks (see module doc)."""
    groups: list[list[dict]] = []
    cur: list[dict] = []
    chars = lambda ws: len(" ".join(_disp(w) for w in ws))  # noqa: E731
    short_tail = lambda w: len(core_of(_disp(w))) <= 2 and not re.search(r"[.!?…,;:]$", _disp(w))  # noqa: E731

    def close(by_limit: bool):
        nonlocal cur
        if not cur:
            return
        if by_limit and len(cur) > 1 and short_tail(cur[-1]):
            tail = cur.pop()
            groups.append(cur)
            cur = [tail]
            return
        groups.append(cur)
        cur = []

    for w in words:
        if cur and float(w["start"]) - float(cur[-1]["end"]) > gap:
            close(False)
        if cur and (len(cur) >= max_words or chars(cur + [w]) > max_chars):
            close(True)
        cur.append(w)
        d = _disp(w)
        if _SENT_END.search(d):
            close(False)
        elif _CLAUSE.search(d) and chars(cur) >= soft_break_min:
            close(False)
    close(False)
    if min_words > 1:  # a lone word that does not end a sentence joins the next group when it fits
        i = 0
        while i + 1 < len(groups):
            g, n = groups[i], groups[i + 1]
            if len(g) >= min_words or _SENT_END.search(_disp(g[-1])) or float(n[0]["start"]) - float(g[-1]["end"]) > gap:
                i += 1
                continue
            if len(g) + len(n) <= max_words + 1 and chars(g + n) <= max_chars * 1.2:
                groups[i:i + 2] = [g + n]
                i = max(0, i - 1)
            else:
                i += 1
    return groups


def balanced_split(items: list, width_of, max_w: float) -> tuple[list, list] | None:
    """Most even two-way split of `items` where both lines fit max_w (None when they do not)."""
    best, best_diff = None, None
    for j in range(1, len(items)):
        a, b = items[:j], items[j:]
        wa, wb = width_of(a), width_of(b)
        if wa > max_w or wb > max_w:
            continue
        diff = abs(wa - wb)
        if best_diff is None or diff < best_diff:
            best, best_diff = (a, b), diff
    return best
