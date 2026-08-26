"""Procedural integer math questions and balloon number options.

Levels 1–2 stay simple. From level 3 onward the problems use two steps,
brackets, mixed operations, multiplication, division, and later squares.
"""

import random
from dataclasses import dataclass


@dataclass
class Question:
    text: str
    answer: int
    operation: str


def generate_question(level):
    level = max(1, int(level))
    if level <= 1:
        return _addition(level)
    if level == 2:
        return random.choice((_addition, _subtraction))(level)

    pool = [_addition_hard, _subtraction_hard, _two_add, _two_add, _multiplication, _multiplication]
    if level >= 4:
        pool.extend((_paren_add_sub, _paren_add_sub, _mul_then_add, _mul_then_add, _division, _two_sub))
    if level >= 5:
        pool.extend((_mul_paren, _mul_paren, _div_then_add, _add_then_mul, _missing_factor_chain))
    if level >= 6:
        pool.extend((_square, _square, _triple_mul, _mixed_paren, _div_paren))
        pool = [fn for fn in pool if fn not in (_addition_hard, _subtraction_hard)]
    if level >= 8:
        pool.extend((_large_mixed, _square_minus, _nested_mul_add, _nested_mul_add))
    return random.choice(pool)(level)


def _addition(level):
    max_sum = 12 + level * 6
    answer = random.randint(1, min(20, max_sum - 1))
    a = random.randint(1, max(1, max_sum - answer))
    total = a + answer
    if random.random() < 0.5:
        return Question(f"{a} + ? = {total}", answer, "+")
    return Question(f"? + {a} = {total}", answer, "+")


def _subtraction(level):
    span = 8 + level * 2
    if random.random() < 0.6:
        answer = random.randint(1, span)
        result = random.randint(1, span)
        a = result + answer
        return Question(f"{a} - ? = {result}", answer, "-")
    a = random.randint(1, 10 + level)
    result = random.randint(1, 10 + level)
    answer = a + result
    return Question(f"? - {a} = {result}", answer, "-")


def _addition_hard(level):
    answer = random.randint(8, 12 + level * 3)
    a = random.randint(12, 18 + level * 4)
    total = a + answer
    if random.random() < 0.5:
        return Question(f"{a} + ? = {total}", answer, "+")
    return Question(f"? + {a} = {total}", answer, "+")


def _subtraction_hard(level):
    answer = random.randint(6, 10 + level * 2)
    result = random.randint(8, 16 + level * 3)
    a = result + answer
    return Question(f"{a} - ? = {result}", answer, "-")


def _two_add(level):
    a = random.randint(4, 9 + level)
    b = random.randint(4, 9 + level)
    answer = random.randint(3, 10 + level)
    total = a + b + answer
    return Question(random.choice((
        f"{a} + {b} + ? = {total}",
        f"{a} + ? + {b} = {total}",
        f"? + {a} + {b} = {total}",
    )), answer, "++")


def _two_sub(level):
    answer = random.randint(3, 8 + level)
    b = random.randint(4, 10 + level)
    result = random.randint(5, 12 + level)
    start = result + b + answer
    return Question(f"{start} - {b} - ? = {result}", answer, "--")


def _multiplication(level):
    hi = 4 + min(8, level)
    answer = random.randint(2, hi)
    a = random.randint(3, 4 + min(8, level))
    product = a * answer
    if random.random() < 0.5:
        return Question(f"{a} × ? = {product}", answer, "*")
    return Question(f"? × {a} = {product}", answer, "*")


def _division(level):
    if random.random() < 0.65:
        answer = random.randint(2, 6 + min(6, level // 2))
        quotient = random.randint(3, 9)
        a = quotient * answer
        return Question(f"{a} ÷ ? = {quotient}", answer, "/")
    a = random.randint(2, 9)
    quotient = random.randint(3, 9)
    answer = a * quotient
    return Question(f"? ÷ {a} = {quotient}", answer, "/")


def _paren_add_sub(level):
    a = random.randint(8, 16 + level)
    b = random.randint(3, 12 + level)
    inner = a + b
    answer = random.randint(2, max(3, inner - 2))
    result = inner - answer
    return Question(f"({a} + {b}) - ? = {result}", answer, "()+-")


def _mul_then_add(level):
    a = random.randint(2, 6 + min(4, level // 2))
    answer = random.randint(2, 8 + min(4, level))
    b = random.randint(2, 12 + level)
    total = a * answer + b
    return Question(f"({a} × ?) + {b} = {total}", answer, "*+")


def _mul_paren(level):
    b = random.randint(1, 8)
    answer = random.randint(2, 9)
    a = random.randint(2, 8)
    total = a * (answer + b)
    return Question(f"{a} × (? + {b}) = {total}", answer, "*()")


def _add_then_mul(level):
    a = random.randint(2, 9)
    b = random.randint(2, 8)
    answer = random.randint(2, 7)
    total = (a + b) * answer
    return Question(f"({a} + {b}) × ? = {total}", answer, "+()*")


def _div_then_add(level):
    answer = random.randint(2, 8)
    quotient = random.randint(3, 8)
    dividend = quotient * answer
    extra = random.randint(4, 15)
    total = quotient + extra
    return Question(f"({dividend} ÷ ?) + {extra} = {total}", answer, "/+")


def _div_paren(level):
    b = random.randint(2, 6)
    answer = random.randint(2, 8)
    inner = answer * b
    a = random.randint(2, 6)
    total = a * inner
    return Question(f"{total} ÷ (? × {b}) = {a}", answer, "/()*")


def _missing_factor_chain(level):
    a = random.randint(2, 6)
    b = random.randint(2, 5)
    answer = random.randint(2, 7)
    extra = random.randint(1, 9)
    total = a * b * answer + extra
    return Question(f"({a} × {b} × ?) + {extra} = {total}", answer, "***+")


def _square(level):
    answer = random.randint(2, 4 + min(8, max(0, level - 3)))
    return Question(f"?² = {answer * answer}", answer, "sq")


def _square_minus(level):
    answer = random.randint(3, 4 + min(6, max(0, level - 3)))
    sq = answer * answer
    sub = random.randint(1, min(12, sq - 1))
    return Question(f"?² - {sub} = {sq - sub}", answer, "sq-")


def _triple_mul(level):
    a = random.randint(2, 5)
    b = random.randint(2, 5)
    answer = random.randint(2, 6)
    return Question(f"{a} × {b} × ? = {a * b * answer}", answer, "***")


def _mixed_paren(level):
    a = random.randint(6, 14)
    b = random.randint(2, 8)
    c = random.randint(2, 7)
    answer = random.randint(2, 9)
    total = (a - b) * c + answer
    return Question(f"({a} - {b}) × {c} + ? = {total}", answer, "mix")


def _large_mixed(level):
    a = random.randint(20, 40 + level)
    b = random.randint(8, 20)
    c = random.randint(3, 9)
    answer = random.randint(4, 12)
    total = a - b + c * answer
    return Question(f"{a} - {b} + ({c} × ?) = {total}", answer, "large")


def _nested_mul_add(level):
    a = random.randint(2, 6)
    b = random.randint(3, 9)
    c = random.randint(2, 8)
    answer = random.randint(2, 8)
    total = a * (b + answer) - c
    return Question(f"{a} × ({b} + ?) - {c} = {total}", answer, "nest")


def balloon_count_for_level(level):
    return min(8, 5 + max(0, (level - 1) // 2))


def generate_options(answer, count):
    """Always includes the correct answer plus nearby wrong numbers."""
    options = {int(answer)}
    candidates = []
    for delta in range(1, 18):
        candidates.append(answer + delta)
        candidates.append(answer - delta)
    candidates.extend((
        answer + 10, answer - 10, answer + 20, answer - 20,
        answer * 2, max(1, answer // 2), abs(answer - 1),
    ))
    text = str(answer)
    if len(text) == 2 and text[0] != text[1]:
        candidates.append(int(text[::-1]))

    random.shuffle(candidates)
    for value in candidates:
        if 1 <= value <= 400 and value not in options:
            options.add(value)
        if len(options) >= count:
            break

    guard = 0
    while len(options) < count and guard < 80:
        guard += 1
        value = answer + random.randint(-18, 18)
        if value <= 0:
            value = random.randint(1, max(12, answer + 8))
        if value != answer:
            options.add(value)

    result = list(options)
    random.shuffle(result)
    if answer not in result:
        result[0] = answer
        random.shuffle(result)
    return result[:count]
