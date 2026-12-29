"""Levels: the mascot grows with the tokens Claude writes. A day is stored once, so nothing counts twice."""

STEP = 5000


def total(days):
    return sum(days.values())


def level(xp):
    n = 1
    while xp >= needed(n + 1):
        n += 1
    return n


def needed(n):
    """Tokens it takes to reach level n."""
    return STEP * (n - 1) ** 2
