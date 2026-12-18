"""Минимальный разрешатель npm-диапазонов версий (без внешних библиотек)."""
import re

_FULL = re.compile(
    r"^(\d+)\.(\d+)\.(\d+)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$"
)
_PART = re.compile(
    r"^[v=]?(\d+|[xX*])?(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def parse_version(s):
    """'1.2.3' -> (1,2,3); версии с пререлизом -> None."""
    m = _FULL.match(s)
    if not m or m.group(4):
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def _partial(s):
    m = _PART.match(s)
    if not m:
        raise ValueError(s)
    return tuple(
        int(g) if g is not None and g.isdigit() else None for g in m.groups()
    )


def _caret_limit(major, minor, patch):
    """Верхняя граница ^1.2.3 равна 2.0.0, а для ^0.2.3 она равна 0.3.0."""
    if major or minor is None:
        return major + 1, 0, 0
    if minor or patch is None:
        return 0, minor + 1, 0
    return 0, 0, patch + 1


def _upper_bound(op, major, minor, patch):
    """Вернуть исключённую границу диапазона или None для точной версии."""
    if op == "^":
        return _caret_limit(major, minor, patch)
    if minor is None:
        return major + 1, 0, 0
    if op == "~" or patch is None:
        return major, minor + 1, 0
    return None


def _comparison(op, lo, hi):
    """Для неполных версий >1.2 означает >=1.3.0, а <=1.2 означает <1.3.0."""
    if op == ">=":
        return lambda v: v >= lo
    if op == "<":
        return lambda v: v < lo
    if op == ">":
        if hi is not None:
            return lambda v: v >= hi
        return lambda v: v > lo
    if op == "<=":
        if hi is not None:
            return lambda v: v < hi
        return lambda v: v <= lo
    if hi is None:
        return lambda v: v == lo
    return lambda v: lo <= v < hi


def _comparator(token):
    """Разобрать одно условие npm и вернуть функцию проверки версии."""
    if token in ("", "*", "x", "X", "latest"):
        return lambda v: True
    match = re.match(r"^(\^|~|>=|<=|>|<|=)?(.*)$", token)
    op, rest = match.groups()
    major, minor, patch = _partial(rest)
    if major is None:
        return lambda v: True
    lo = (major, minor or 0, patch or 0)
    hi = _upper_bound(op, major, minor, patch)
    return _comparison(op, lo, hi)


def _range_predicate(part):
    part = part.strip()
    if " - " in part:
        lo, hi = part.split(" - ", 1)
        part = f">={lo.strip()} <={hi.strip()}"
    part = re.sub(r"(>=|<=|>|<|=|\^|~)\s+", r"\1", part)
    comps = [_comparator(t) for t in part.split()] or [_comparator("*")]
    return lambda v: all(c(v) for c in comps)


def max_satisfying(versions, spec):
    """Вернуть наибольшую версию по spec или None."""
    try:
        preds = [_range_predicate(p) for p in spec.split("||")]
    except ValueError:
        return None
    best, best_t = None, None
    for s in versions:
        t = parse_version(s)
        if t is None:
            continue
        if any(p(t) for p in preds) and (best_t is None or t > best_t):
            best, best_t = s, t
    return best
