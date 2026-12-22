"""Shared helpers for the area modules."""
BUREAU_LIT, BUREAU_VAR = 'सिबिल', '{{stab_bureau_word}}'
BRANCH_CARE = 'the branch or customer care'
HT = (f'[[IF help_target__branch_care]]{BRANCH_CARE}[[ENDIF help_target__branch_care]]'
      '[[IF help_target__care]]customer care[[ENDIF help_target__care]]'
      '[[IF help_target__branch]]the branch[[ENDIF help_target__branch]]')


def _follow(s, t, day=True):
    """Make s follow what the values module already did to t (bureau word, help target)."""
    if BUREAU_VAR in t:
        s = s.replace(BUREAU_LIT, BUREAU_VAR)
    if 'help_target__' in t and BRANCH_CARE in s:
        parts = s.split(HT)  # leave already-switched copies alone
        s = HT.join(p.replace(BRANCH_CARE, HT) for p in parts)
    if day:
        for lit, chain, marker in FOLLOW:
            if marker in t and marker not in s and lit in s:
                s = s.replace(lit, chain)
    return s


# set by the rules module: (base literal, its select chain, flag marker) — e.g. the spoken
# last payment day उनतीस, "at least one EMI". Later modules' anchors and new text follow them.
FOLLOW = []


def rep(t, a, b, n, where, day=True):
    """Replace a with b, asserting a occurs exactly n times (n=0 is never allowed).
    After the values module has run, both a and b are read the way values left the text:
    a literal सिबिल means {{stab_bureau_word}} and "the branch or customer care" follows help_target."""
    if t.count(a) != n:
        a = _follow(a, t, day)
    b = _follow(b, t, day)
    c = t.count(a)
    assert n > 0 and c == n, f'{where}: expected {n}x {a!r}, found {c}'
    return t.replace(a, b)


def IF(flag, yes, no=None):
    """[[IF flag]]yes[[ELSE flag]]no[[ENDIF flag]] (no ELSE when no is None)."""
    if no is None:
        return f'[[IF {flag}]]{yes}[[ENDIF {flag}]]'
    return f'[[IF {flag}]]{yes}[[ELSE {flag}]]{no}[[ENDIF {flag}]]'


def G(f, m):
    """Bot first-person form: female f, male m."""
    return IF('agent_gender__female', f, m)
