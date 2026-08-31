
import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import math
import json
from pathlib import Path
from collections import defaultdict

# ============================================================
# FLOW TRADERS PRACTICE SIMULATOR
# ------------------------------------------------------------
# Mental Math:
#   - 60 questions
#   - 6 minutes
#   - +1 correct, -1 wrong, 0 unanswered
#   - no skipping / no going back
#
# Sequences:
#   - 26 questions
#   - 25 minutes
#   - +1 correct, -1 wrong, 0 unanswered
#   - free navigation
#
# Questions are generated locally. They are NOT proprietary
# Flow Traders / TradingInterview questions.
# ============================================================


MENTAL_QUESTIONS = 60
MENTAL_SECONDS = 6 * 60

SEQUENCE_QUESTIONS = 26
SEQUENCE_SECONDS = 25 * 60


# -----------------------------
# Utility functions
# -----------------------------

def fmt(x, decimals=3):
    """Compact numerical formatting."""
    x = round(float(x), decimals)
    if abs(x - round(x)) < 1e-10:
        return str(int(round(x)))
    return f"{x:.{decimals}f}".rstrip("0").rstrip(".")


def shuffled_options(correct, distractors):
    vals = [str(correct)]
    for d in distractors:
        s = str(d)
        if s not in vals:
            vals.append(s)
        if len(vals) == 4:
            break

    while len(vals) < 4:
        try:
            c = float(correct)
            delta = max(1, abs(c) * 0.05)
            d = fmt(c + random.choice([-1, 1]) * delta * random.randint(1, 3), 3)
        except Exception:
            d = str(random.randint(1, 999))
        if d not in vals:
            vals.append(d)

    random.shuffle(vals)
    return vals


def numeric_options(correct, decimal_places=2, relative=0.05, extras=None):
    extras = extras or []
    c = float(correct)

    values = [fmt(c, decimal_places)]

    for x in extras:
        s = fmt(x, decimal_places)
        if s not in values:
            values.append(s)

    attempt = 0
    while len(values) < 4:
        attempt += 1
        sign = -1 if attempt % 2 else 1
        mult = (attempt + 1) // 2
        delta = max(10 ** (-decimal_places), abs(c) * relative)
        x = c + sign * mult * delta
        s = fmt(x, decimal_places)
        if s not in values:
            values.append(s)

    values = values[:4]
    random.shuffle(values)
    return values


# ============================================================
# Mental Math generators
# ============================================================

COMMON_FACTORS = [
    0.05, 0.1, 0.125, 0.2, 0.25, 0.4, 0.5,
    0.6, 0.625, 0.75, 0.8, 1.25, 1.5, 2, 2.5, 4, 5
]

COMMON_PERCENTAGES = [
    12.5, 20, 25, 30, 37.5, 40, 50, 60, 62.5,
    70, 72, 73, 75, 80, 87.5
]


def q_decimal_product():
    # e.g. 10.7 × 13.2
    a = random.randint(71, 159) / 10
    b = random.randint(71, 159) / 10
    c = a * b

    distractors = [
        c + a / 10,
        c - b / 10,
        c + 1,
        c - 1,
    ]

    return {
        "question": f"{fmt(a,1)} × {fmt(b,1)} = ?",
        "answer": fmt(c, 2),
        "options": numeric_options(c, 2, extras=distractors),
        "category": "Decimal multiplication",
        "explanation": f"{fmt(a,1)} × {fmt(b,1)} = {fmt(c,2)}",
    }


def q_harder_decimal_product():
    # Slightly harder: one number 1 decimal, one 2 decimals
    a = random.randint(51, 199) / 10
    b = random.randint(105, 995) / 100
    c = a * b

    return {
        "question": f"{fmt(a,1)} × {fmt(b,2)} = ?",
        "answer": fmt(c, 3),
        "options": numeric_options(
            c, 3,
            extras=[c + b, c - b, c + a / 10, c - a / 10]
        ),
        "category": "Decimal multiplication",
        "explanation": f"{fmt(a,1)} × {fmt(b,2)} = {fmt(c,3)}",
    }


def q_integer_product():
    a = random.randint(17, 89)
    b = random.randint(12, 49)
    c = a * b

    return {
        "question": f"{a} × {b} = ?",
        "answer": str(c),
        "options": numeric_options(
            c, 0, relative=0.03,
            extras=[c + a, c - b, c + 10, c - 10]
        ),
        "category": "Integer multiplication",
        "explanation": f"{a} × {b} = {c}",
    }


def q_decimal_division():
    divisor = random.randint(11, 49) / 10
    quotient = random.randint(12, 65)
    numerator = divisor * quotient

    return {
        "question": f"{fmt(numerator,2)} ÷ {fmt(divisor,1)} = ?",
        "answer": str(quotient),
        "options": numeric_options(
            quotient, 0,
            extras=[quotient + 2, quotient - 2, quotient + 5, quotient - 5]
        ),
        "category": "Decimal division",
        "explanation": f"{fmt(numerator,2)} ÷ {fmt(divisor,1)} = {quotient}",
    }


def q_missing_multiplier_right():
    # e.g. 146 × ? = 36.5
    a = random.randint(24, 180)
    f = random.choice(COMMON_FACTORS)
    result = a * f

    close_factors = sorted(
        [x for x in COMMON_FACTORS if x != f],
        key=lambda x: abs(x - f)
    )[:5]

    opts = [fmt(f, 3)] + [fmt(x, 3) for x in random.sample(close_factors, 3)]
    random.shuffle(opts)

    return {
        "question": f"{a} × ? = {fmt(result,3)}",
        "answer": fmt(f, 3),
        "options": opts,
        "category": "Missing operand",
        "explanation": f"? = {fmt(result,3)} ÷ {a} = {fmt(f,3)}",
    }


def q_missing_multiplier_left():
    # e.g. ? × 0.2 = 22.8
    x = random.randint(24, 180)
    f = random.choice(COMMON_FACTORS)
    result = x * f

    return {
        "question": f"? × {fmt(f,3)} = {fmt(result,3)}",
        "answer": str(x),
        "options": numeric_options(
            x, 0,
            extras=[x + 5, x - 5, x + 10, x - 10]
        ),
        "category": "Missing operand",
        "explanation": f"? = {fmt(result,3)} ÷ {fmt(f,3)} = {x}",
    }


def q_missing_divisor():
    quotient = random.randint(24, 160)
    divisor = random.choice(COMMON_FACTORS)
    numerator = quotient * divisor

    close = sorted(
        [x for x in COMMON_FACTORS if x != divisor],
        key=lambda x: abs(x - divisor)
    )[:5]

    opts = [fmt(divisor,3)] + [fmt(x,3) for x in random.sample(close,3)]
    random.shuffle(opts)

    return {
        "question": f"{fmt(numerator,3)} ÷ ? = {quotient}",
        "answer": fmt(divisor,3),
        "options": opts,
        "category": "Missing operand",
        "explanation": f"? = {fmt(numerator,3)} ÷ {quotient} = {fmt(divisor,3)}",
    }


def q_reverse_percentage():
    # e.g. 58.4 is ...% of 80
    base = random.choice([40, 50, 60, 70, 80, 90, 100, 120, 160, 200, 240])
    p = random.choice(COMMON_PERCENTAGES)
    value = base * p / 100

    return {
        "question": f"{fmt(value,2)} is ...% of {base}",
        "answer": fmt(p,1),
        "options": numeric_options(
            p, 1,
            extras=[p - 5, p + 5, p - 2, p + 2]
        ),
        "category": "Reverse percentage",
        "explanation": f"{fmt(value,2)} ÷ {base} × 100 = {fmt(p,1)}%",
    }


def q_percentage_of():
    base = random.choice([48, 64, 72, 80, 96, 120, 160, 200, 240, 320])
    p = random.choice(COMMON_PERCENTAGES)
    value = base * p / 100

    return {
        "question": f"{fmt(p,1)}% of {base} = ?",
        "answer": fmt(value,2),
        "options": numeric_options(
            value, 2,
            extras=[
                value + base / 20,
                value - base / 20,
                value + base / 40,
                value - base / 40,
            ]
        ),
        "category": "Percentage",
        "explanation": f"{fmt(p,1)}% of {base} = {fmt(value,2)}",
    }


def q_fraction_decimal():
    pool = [
        (1,8),(1,5),(1,4),(3,8),(2,5),(1,2),
        (3,5),(5,8),(3,4),(4,5),(7,8),(5,4),(3,2)
    ]
    n, d = random.choice(pool)
    val = n / d

    candidate_vals = [a/b for a,b in pool if (a,b)!=(n,d)]
    candidate_vals.sort(key=lambda x: abs(x-val))

    options = [fmt(val,3)] + [fmt(x,3) for x in random.sample(candidate_vals[:6],3)]
    random.shuffle(options)

    return {
        "question": f"{n}/{d} = ?",
        "answer": fmt(val,3),
        "options": options,
        "category": "Fractions",
        "explanation": f"{n} ÷ {d} = {fmt(val,3)}",
    }


def q_fraction_of_number():
    fractions = [
        (1,8),(1,5),(1,4),(3,8),(2,5),(3,5),(5,8),(3,4),(4,5),(7,8)
    ]
    n, d = random.choice(fractions)
    multiplier = random.randint(4, 25)
    number = d * multiplier
    answer = number * n / d

    return {
        "question": f"{n}/{d} of {number} = ?",
        "answer": fmt(answer,2),
        "options": numeric_options(
            answer, 2,
            extras=[answer+n, answer-d, answer+multiplier, answer-multiplier]
        ),
        "category": "Fractions",
        "explanation": f"{n}/{d} × {number} = {fmt(answer,2)}",
    }


def generate_mental_questions():
    # Weighted deliberately toward the question families that are
    # more annoying under Flow-style time pressure.
    generators = [
        q_decimal_product,
        q_decimal_product,
        q_harder_decimal_product,
        q_integer_product,
        q_decimal_division,
        q_missing_multiplier_right,
        q_missing_multiplier_right,
        q_missing_multiplier_left,
        q_missing_multiplier_left,
        q_missing_divisor,
        q_missing_divisor,
        q_reverse_percentage,
        q_reverse_percentage,
        q_percentage_of,
        q_fraction_decimal,
        q_fraction_of_number,
    ]

    return [random.choice(generators)() for _ in range(MENTAL_QUESTIONS)]


# ============================================================
# Sequence generators
# ============================================================

def seq_options(correct, extras=None):
    extras = extras or []
    c = int(correct)
    mag = max(1, round(abs(c) * 0.06))

    vals = [c] + extras + [
        c-mag, c+mag,
        c-2*mag, c+2*mag
    ]

    unique = []
    for v in vals:
        if v not in unique:
            unique.append(v)

    while len(unique) < 4:
        x = c + random.randint(-20,20)
        if x not in unique:
            unique.append(x)

    options = [str(x) for x in unique[:4]]
    random.shuffle(options)
    return options


def make_seq(terms, nxt, category, explanation, extras=None):
    return {
        "question": ", ".join(map(str, terms)) + ", ?",
        "answer": str(nxt),
        "options": seq_options(nxt, extras),
        "category": category,
        "explanation": explanation,
    }


def s_arithmetic():
    s = random.randint(3,25)
    d = random.randint(4,17)
    terms = [s+i*d for i in range(6)]
    return make_seq(
        terms, terms[-1]+d,
        "Arithmetic progression",
        f"Add {d} each time."
    )


def s_geometric():
    s = random.randint(1,5)
    r = random.randint(2,4)
    terms = [s]
    for _ in range(4):
        terms.append(terms[-1]*r)
    return make_seq(
        terms, terms[-1]*r,
        "Geometric progression",
        f"Multiply by {r} each time."
    )


def s_growing_difference():
    start = random.randint(4,20)
    gap = random.randint(2,7)
    increment = random.randint(2,5)

    terms = [start]
    current_gap = gap
    for _ in range(5):
        terms.append(terms[-1] + current_gap)
        current_gap += increment

    nxt = terms[-1] + current_gap

    return make_seq(
        terms, nxt,
        "Quadratic / growing differences",
        f"The successive differences increase by {increment}."
    )


def s_square_difference():
    start = random.randint(1,15)
    terms = [start]
    gaps = [1,4,9,16,25]
    for g in gaps:
        terms.append(terms[-1] + g)
    nxt = terms[-1] + 36

    return make_seq(
        terms, nxt,
        "Square-number differences",
        "Differences are 1², 2², 3², 4², 5², then 6²."
    )


def s_alternating_difference():
    start = random.randint(5,25)
    a = random.randint(2,8)
    b = random.randint(9,18)

    terms = [start]
    for i in range(5):
        terms.append(terms[-1] + (a if i%2==0 else b))

    nxt = terms[-1] + b

    return make_seq(
        terms, nxt,
        "Alternating rule",
        f"Alternate +{a}, +{b}."
    )


def s_multiply_add():
    m = random.randint(2,3)
    add = random.randint(1,6)
    terms = [random.randint(2,8)]

    for _ in range(4):
        terms.append(terms[-1]*m + add)

    nxt = terms[-1]*m + add

    return make_seq(
        terms, nxt,
        "Multiply + add",
        f"Each term = previous × {m} + {add}."
    )


def s_multiply_subtract():
    m = random.randint(2,3)
    sub = random.randint(1,5)
    terms = [random.randint(4,10)]

    for _ in range(4):
        terms.append(terms[-1]*m - sub)

    nxt = terms[-1]*m - sub

    return make_seq(
        terms, nxt,
        "Multiply - subtract",
        f"Each term = previous × {m} - {sub}."
    )


def s_alternating_operations():
    add = random.randint(2,7)
    mult = random.randint(2,3)
    terms = [random.randint(2,9)]

    for i in range(5):
        if i%2==0:
            terms.append(terms[-1] + add)
        else:
            terms.append(terms[-1] * mult)

    nxt = terms[-1] * mult

    return make_seq(
        terms, nxt,
        "Alternating operations",
        f"Alternate +{add}, ×{mult}."
    )


def s_interleaved_arithmetic():
    a = random.randint(2,15)
    b = random.randint(20,40)
    d1 = random.randint(3,9)
    d2 = random.randint(4,11)

    terms = []
    for k in range(3):
        terms.append(a + k*d1)
        terms.append(b + k*d2)

    nxt = a + 3*d1

    return make_seq(
        terms, nxt,
        "Interleaved sequences",
        f"Odd positions: +{d1}; even positions: +{d2}."
    )


def s_interleaved_geometric():
    a = random.randint(1,4)
    b = random.randint(2,6)
    r1 = random.randint(2,3)
    r2 = random.randint(2,3)

    terms = []
    for k in range(3):
        terms.append(a * (r1**k))
        terms.append(b * (r2**k))

    nxt = a * (r1**3)

    return make_seq(
        terms, nxt,
        "Interleaved geometric",
        f"Odd positions ×{r1}; even positions ×{r2}."
    )


def s_fibonacci():
    a = random.randint(1,6)
    b = random.randint(2,9)
    terms = [a,b]

    while len(terms) < 6:
        terms.append(terms[-1] + terms[-2])

    nxt = terms[-1] + terms[-2]

    return make_seq(
        terms, nxt,
        "Fibonacci-style recurrence",
        "Each term is the sum of the previous two."
    )


def s_lucas_like():
    a = random.randint(1,5)
    b = random.randint(2,8)
    k = random.randint(1,3)
    terms = [a,b]

    while len(terms) < 6:
        terms.append(terms[-1] + terms[-2] + k)

    nxt = terms[-1] + terms[-2] + k

    return make_seq(
        terms, nxt,
        "Two-term recurrence",
        f"Each term = previous two terms added together, then +{k}."
    )


def s_pell():
    a = random.randint(1,3)
    b = random.randint(2,5)
    terms = [a,b]

    while len(terms) < 6:
        terms.append(2*terms[-1] + terms[-2])

    nxt = 2*terms[-1] + terms[-2]

    return make_seq(
        terms, nxt,
        "Pell-style recurrence",
        "Each term = 2 × previous + term before that."
    )


def s_rising_multiplier():
    terms = [random.randint(1,3)]
    for m in range(2,6):
        terms.append(terms[-1] * m)
    nxt = terms[-1] * 6

    return make_seq(
        terms, nxt,
        "Increasing multiplier",
        "Multiply successively by 2, 3, 4, 5, then 6."
    )


def s_rising_multiplier_plus():
    add = random.randint(1,4)
    terms = [random.randint(1,3)]

    for m in range(2,6):
        terms.append(terms[-1] * m + add)

    nxt = terms[-1] * 6 + add

    return make_seq(
        terms, nxt,
        "Increasing multiplier + constant",
        f"Multiply by 2,3,4,5,6 successively and add {add} each time."
    )


def s_prime_gaps():
    gaps = [2,3,5,7,11]
    start = random.randint(4,15)
    terms = [start]

    for g in gaps:
        terms.append(terms[-1] + g)

    nxt = terms[-1] + 13

    return make_seq(
        terms, nxt,
        "Prime-number differences",
        "Differences are consecutive primes: 2, 3, 5, 7, 11, 13."
    )


def s_product_previous():
    a = 2
    b = random.choice([2,3])
    terms = [a,b]

    while len(terms) < 5:
        terms.append(terms[-1] * terms[-2])

    nxt = terms[-1] * terms[-2]

    return make_seq(
        terms, nxt,
        "Product recurrence",
        "Each term is the product of the previous two."
    )


def s_cubes_plus():
    base = random.randint(0,5)
    terms = [base + n**3 for n in range(1,6)]
    nxt = base + 6**3

    return make_seq(
        terms, nxt,
        "Cubic pattern",
        f"Terms are n³ + {base}."
    )


def generate_sequence_questions():
    # 26 = two passes over 13 families, with fresh random parameters.
    core = [
        s_growing_difference,
        s_square_difference,
        s_alternating_difference,
        s_multiply_add,
        s_multiply_subtract,
        s_alternating_operations,
        s_interleaved_arithmetic,
        s_interleaved_geometric,
        s_fibonacci,
        s_lucas_like,
        s_pell,
        s_rising_multiplier,
        s_rising_multiplier_plus,
        s_prime_gaps,
        s_product_previous,
        s_cubes_plus,
        s_arithmetic,
        s_geometric,
    ]

    chosen = []
    # Ensure a strong mix of medium/hard families.
    mandatory = [
        s_growing_difference,
        s_square_difference,
        s_alternating_difference,
        s_multiply_add,
        s_alternating_operations,
        s_interleaved_arithmetic,
        s_interleaved_geometric,
        s_fibonacci,
        s_lucas_like,
        s_pell,
        s_rising_multiplier,
        s_prime_gaps,
        s_product_previous,
    ]

    chosen.extend(mandatory)

    while len(chosen) < SEQUENCE_QUESTIONS:
        chosen.append(random.choice(core))

    random.shuffle(chosen)
    return [g() for g in chosen[:SEQUENCE_QUESTIONS]]


# ============================================================
# GUI
# ============================================================


# ============================================================
# Persistent training data
# ============================================================

BUILD_VERSION = "v4.1-mistakes-fixed"
MASTERY_STREAK = 3
DATA_FILE = Path(__file__).resolve().with_name("flow_traders_progress.json")


def fresh_progress():
    return {
        "category_stats": {},
        "mistakes": [],
        "attempts": []
    }


def save_progress(data):
    """Save progress atomically beside this Python file."""
    tmp = DATA_FILE.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    tmp.replace(DATA_FILE)


def load_progress():
    if not DATA_FILE.exists():
        data = fresh_progress()
        save_progress(data)
        return data

    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except Exception:
        return fresh_progress()

    if not isinstance(data, dict):
        return fresh_progress()

    data.setdefault("category_stats", {})
    data.setdefault("mistakes", [])
    data.setdefault("attempts", [])
    return data


def ensure_category(progress, category):
    return progress["category_stats"].setdefault(
        category,
        {
            "correct": 0,
            "wrong": 0,
            "unanswered": 0,
            "last_seen": None
        }
    )


def mistake_key(q):
    return f"{q['category']}|||{q['question']}|||{q['answer']}"


def record_exact_mistake(progress, q, mode):
    key = mistake_key(q)

    for item in progress["mistakes"]:
        if item.get("key") == key:
            item["times_missed"] = item.get("times_missed", 0) + 1
            item["mastery_streak"] = 0
            item["active"] = True
            item["mode"] = mode
            return

    progress["mistakes"].append({
        "key": key,
        "mode": mode,
        "question": q["question"],
        "answer": q["answer"],
        "options": list(q["options"]),
        "category": q["category"],
        "explanation": q["explanation"],
        "times_missed": 1,
        "mastery_streak": 0,
        "active": True
    })


def active_mistakes(progress, mode=None):
    items = [
        x for x in progress["mistakes"]
        if x.get("active", True)
    ]

    if mode is not None:
        items = [
            x for x in items
            if x.get("mode") == mode
        ]

    return items


def update_mistake_mastery(progress, q, correct):
    """
    Exact-mistake practice:
      - correct answer => remove the mistake immediately
      - wrong answer   => keep/reactivate it
    """
    key = mistake_key(q)

    for item in progress["mistakes"]:
        if item.get("key") != key:
            continue

        if correct:
            item["mastery_streak"] = 1
            item["active"] = False
        else:
            item["mastery_streak"] = 0
            item["active"] = True
            item["times_missed"] = item.get("times_missed", 0) + 1
        return

def saved_item_to_question(item):
    options = [str(x) for x in item.get("options", [])]
    answer = str(item["answer"])

    if answer not in options:
        options.append(answer)

    # Remove duplicates, preserve order.
    unique = []
    for x in options:
        if x not in unique:
            unique.append(x)

    while len(unique) < 4:
        try:
            base = float(answer)
            candidate = fmt(
                base + random.choice([-1, 1]) * random.randint(1, 5),
                3
            )
        except Exception:
            candidate = str(random.randint(1, 999))

        if candidate not in unique:
            unique.append(candidate)

    unique = unique[:4]
    random.shuffle(unique)

    return {
        "question": item["question"],
        "answer": answer,
        "options": unique,
        "category": item["category"],
        "explanation": item.get("explanation", "")
    }


MENTAL_GENERATORS_BY_CATEGORY = {
    "Decimal multiplication": [
        q_decimal_product,
        q_harder_decimal_product
    ],
    "Integer multiplication": [
        q_integer_product
    ],
    "Decimal division": [
        q_decimal_division
    ],
    "Missing operand": [
        q_missing_multiplier_right,
        q_missing_multiplier_left,
        q_missing_divisor
    ],
    "Reverse percentage": [
        q_reverse_percentage
    ],
    "Percentage": [
        q_percentage_of
    ],
    "Fractions": [
        q_fraction_decimal,
        q_fraction_of_number
    ]
}


SEQUENCE_GENERATORS_BY_CATEGORY = {
    "Arithmetic progression": [s_arithmetic],
    "Geometric progression": [s_geometric],
    "Quadratic / growing differences": [s_growing_difference],
    "Square-number differences": [s_square_difference],
    "Alternating rule": [s_alternating_difference],
    "Multiply + add": [s_multiply_add],
    "Multiply - subtract": [s_multiply_subtract],
    "Alternating operations": [s_alternating_operations],
    "Interleaved sequences": [s_interleaved_arithmetic],
    "Interleaved geometric": [s_interleaved_geometric],
    "Fibonacci-style recurrence": [s_fibonacci],
    "Two-term recurrence": [s_lucas_like],
    "Pell-style recurrence": [s_pell],
    "Increasing multiplier": [s_rising_multiplier],
    "Increasing multiplier + constant": [s_rising_multiplier_plus],
    "Prime-number differences": [s_prime_gaps],
    "Product recurrence": [s_product_previous],
    "Cubic pattern": [s_cubes_plus]
}


def ranked_weak_categories(progress, mode):
    mapping = (
        MENTAL_GENERATORS_BY_CATEGORY
        if mode == "mental"
        else SEQUENCE_GENERATORS_BY_CATEGORY
    )

    rows = []

    for category in mapping:
        s = progress["category_stats"].get(category, {})
        c = s.get("correct", 0)
        w = s.get("wrong", 0)
        u = s.get("unanswered", 0)
        total = c + w + u

        if total == 0:
            weakness = 0.50
        else:
            weakness = (w + 0.65 * u + 1.5) / (total + 3)

        rows.append((weakness, total, category))

    rows.sort(reverse=True)
    return rows


def generate_weak_questions(progress, mode, count):
    mapping = (
        MENTAL_GENERATORS_BY_CATEGORY
        if mode == "mental"
        else SEQUENCE_GENERATORS_BY_CATEGORY
    )

    weakest = ranked_weak_categories(progress, mode)[:5]

    categories = [row[2] for row in weakest]
    raw_weights = [max(0.05, row[0]) for row in weakest]
    total = sum(raw_weights)
    weights = [x / total for x in raw_weights]

    questions = []

    for _ in range(count):
        category = random.choices(
            categories,
            weights=weights,
            k=1
        )[0]

        generator = random.choice(mapping[category])
        questions.append(generator())

    return questions


# ============================================================
# GUI
# ============================================================

class FlowSimulator(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title(f"Flow Traders OA Simulator {BUILD_VERSION}")
        self.geometry("1000x740")
        self.minsize(800, 620)

        self.progress_data = load_progress()

        self.mode = None
        self.practice_kind = None
        self.questions = []
        self.answers = []
        self.index = 0
        self.deadline = None
        self.timer_job = None
        self.finished = False
        self.free_navigation = False

        self.configure(bg="#f4f5f7")

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.style.configure(
            "TButton",
            font=("Segoe UI", 11),
            padding=8
        )
        self.style.configure(
            "Title.TLabel",
            font=("Segoe UI", 22, "bold")
        )
        self.style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 11)
        )
        self.style.configure(
            "Question.TLabel",
            font=("Segoe UI", 27, "bold")
        )
        self.style.configure(
            "Timer.TLabel",
            font=("Consolas", 20, "bold")
        )
        self.style.configure(
            "Small.TLabel",
            font=("Segoe UI", 9)
        )
        self.style.configure(
            "Header.TLabel",
            font=("Segoe UI", 12, "bold")
        )

        self.bind("<Key>", self.on_key)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        print("\n=== FLOW TRADERS SIMULATOR ===")
        print("Build:", BUILD_VERSION)
        print("Python file:", Path(__file__).resolve())
        print("Progress JSON:", DATA_FILE)
        print("==============================\n")

        self.show_home()

    def on_close(self):
        save_progress(self.progress_data)
        self.destroy()

    def clear(self):
        if self.timer_job is not None:
            try:
                self.after_cancel(self.timer_job)
            except Exception:
                pass
            self.timer_job = None

        for widget in self.winfo_children():
            widget.destroy()

    # --------------------------------------------------------
    # Home
    # --------------------------------------------------------

    def show_home(self):
        self.clear()
        self.finished = False
        self.progress_data = load_progress()

        outer = ttk.Frame(self, padding=28)
        outer.pack(fill="both", expand=True)

        ttk.Label(
            outer,
            text=f"Flow Traders OA Simulator {BUILD_VERSION}",
            style="Title.TLabel"
        ).pack(pady=(20, 5))

        ttk.Label(
            outer,
            text="Persistent mistakes, weak-area practice and full simulations",
            style="Subtitle.TLabel"
        ).pack(pady=(0, 15))

        status = ttk.Frame(outer)
        status.pack(pady=(0, 15))

        ttk.Label(
            status,
            text=f"Active mistakes: {len(active_mistakes(self.progress_data))}",
            style="Header.TLabel"
        ).pack(side="left", padx=12)

        ttk.Label(
            status,
            text=f"Saved sessions: {len(self.progress_data['attempts'])}",
            style="Header.TLabel"
        ).pack(side="left", padx=12)

        cards = ttk.Frame(outer)
        cards.pack(fill="x", padx=50)

        self.build_home_mode(cards, "mental")
        self.build_home_mode(cards, "sequences")

        utilities = ttk.Frame(outer)
        utilities.pack(pady=15)

        ttk.Button(
            utilities,
            text="Statistics",
            command=self.show_statistics
        ).pack(side="left", padx=6)

        ttk.Button(
            utilities,
            text="Show JSON path",
            command=self.show_json_path
        ).pack(side="left", padx=6)

        ttk.Button(
            utilities,
            text="Reset progress",
            command=self.reset_progress
        ).pack(side="left", padx=6)

        ttk.Label(
            outer,
            text=(
                f"Data file: {DATA_FILE.name} · "
                f"A saved error is mastered after {MASTERY_STREAK} "
                f"consecutive correct reviews."
            ),
            style="Small.TLabel"
        ).pack(side="bottom", pady=12)

    def build_home_mode(self, parent, mode):
        mental = mode == "mental"
        title = "Mental Math" if mental else "Sequences"

        card = ttk.LabelFrame(
            parent,
            text=title,
            padding=18
        )
        card.pack(fill="x", pady=8)

        ttk.Label(
            card,
            text=(
                "60 questions · 6 minutes · +1 / −1 / 0"
                if mental
                else "26 questions · 25 minutes · +1 / −1 / 0"
            ),
            style="Header.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            card,
            text=(
                "No skipping and no going back"
                if mental
                else "Free navigation"
            )
        ).pack(anchor="w", pady=(4, 10))

        row = ttk.Frame(card)
        row.pack(fill="x")

        ttk.Button(
            row,
            text="Start full test",
            command=lambda: self.start_full_test(mode)
        ).pack(side="left", padx=(0, 7))

        ttk.Button(
            row,
            text="Practice weak types",
            command=lambda: self.start_weak_practice(mode)
        ).pack(side="left", padx=7)

        count = len(active_mistakes(self.progress_data, mode))
        mistake_button = ttk.Button(
            row,
            text=f"Test de fallos ({count})",
            command=lambda: self.start_exact_mistakes(mode)
        )
        mistake_button.pack(side="left", padx=7)

        if count == 0:
            mistake_button.config(state="disabled")

    def show_json_path(self):
        messagebox.showinfo(
            "Progress JSON",
            f"Progress is stored here:\n\n{DATA_FILE}"
        )

    # --------------------------------------------------------
    # Session creation
    # --------------------------------------------------------

    def start_full_test(self, mode):
        self.practice_kind = "full"

        if mode == "mental":
            questions = generate_mental_questions()
            seconds = MENTAL_SECONDS
        else:
            questions = generate_sequence_questions()
            seconds = SEQUENCE_SECONDS

        self.start_session(
            mode,
            questions,
            seconds,
            None
        )

    def start_weak_practice(self, mode):
        self.practice_kind = "weak"

        count = 30 if mode == "mental" else 20

        questions = generate_weak_questions(
            self.progress_data,
            mode,
            count
        )

        title = (
            "Mental Math · Weak Types"
            if mode == "mental"
            else "Sequences · Weak Types"
        )

        self.start_session(
            mode,
            questions,
            None,
            title
        )

    def start_exact_mistakes(self, mode):
        items = active_mistakes(
            self.progress_data,
            mode
        )

        if not items:
            messagebox.showinfo(
                "No mistakes",
                "There are no active saved mistakes for this mode."
            )
            return

        random.shuffle(items)

        questions = [
            saved_item_to_question(item)
            for item in items
        ]

        self.practice_kind = "exact"

        self.start_session(
            mode,
            questions,
            None,
            (
                "Mental Math · Test de fallos"
                if mode == "mental"
                else "Sequences · Test de fallos"
            )
        )

    def start_session(
        self,
        mode,
        questions,
        seconds,
        custom_title
    ):
        self.clear()

        self.mode = mode
        self.questions = questions
        self.answers = [None] * len(questions)
        self.index = 0
        self.finished = False

        self.deadline = (
            time.monotonic() + seconds
            if seconds is not None
            else None
        )

        # Only real Mental Math simulation is locked.
        self.free_navigation = (
            mode == "sequences"
            or self.practice_kind != "full"
        )

        self.build_test_ui(custom_title)
        self.render_question()

        if seconds is None:
            self.timer_label.config(text="PRACTICE")
        else:
            self.update_timer()

    # --------------------------------------------------------
    # Test UI
    # --------------------------------------------------------

    def build_test_ui(self, custom_title=None):
        outer = ttk.Frame(self, padding=20)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x")

        title = custom_title or (
            "Mental Math"
            if self.mode == "mental"
            else "Sequences"
        )

        if self.practice_kind == "full":
            subtitle = (
                "60 questions / 6 min · no skip / no back"
                if self.mode == "mental"
                else "26 questions / 25 min · free navigation"
            )
        elif self.practice_kind == "weak":
            subtitle = "Fresh questions focused on weak areas · untimed"
        else:
            subtitle = "Saved mistakes · untimed · correct answers are removed immediately"

        left = ttk.Frame(header)
        left.pack(side="left")

        ttk.Label(
            left,
            text=title,
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            left,
            text=subtitle,
            style="Subtitle.TLabel"
        ).pack(anchor="w")

        right = ttk.Frame(header)
        right.pack(side="right")

        self.timer_label = ttk.Label(
            right,
            text="",
            style="Timer.TLabel"
        )
        self.timer_label.pack(anchor="e")

        self.progress_label = ttk.Label(
            right,
            text=""
        )
        self.progress_label.pack(anchor="e")

        ttk.Separator(outer).pack(
            fill="x",
            pady=15
        )

        body = ttk.Frame(outer)
        body.pack(fill="both", expand=True)

        # Intentionally NO category/pattern label here.
        self.question_label = ttk.Label(
            body,
            text="",
            style="Question.TLabel",
            anchor="center",
            justify="center"
        )
        self.question_label.pack(
            fill="x",
            pady=(55, 30)
        )

        options_frame = ttk.Frame(body)
        options_frame.pack(
            fill="x",
            padx=90
        )

        self.option_buttons = []

        for i in range(4):
            button = ttk.Button(
                options_frame,
                text="",
                command=lambda idx=i: self.choose_option(idx)
            )
            button.pack(fill="x", pady=6)
            self.option_buttons.append(button)

        if self.free_navigation:
            nav = ttk.Frame(body)
            nav.pack(
                fill="x",
                padx=90,
                pady=(25, 0)
            )

            self.prev_btn = ttk.Button(
                nav,
                text="← Previous",
                command=self.previous_question
            )
            self.prev_btn.pack(side="left")

            self.next_btn = ttk.Button(
                nav,
                text="Next / Skip →",
                command=self.next_question
            )
            self.next_btn.pack(side="right")

            self.nav_frame = ttk.Frame(body)
            self.nav_frame.pack(
                fill="x",
                padx=60,
                pady=15
            )

            self.nav_buttons = []
            columns = 13

            for i in range(len(self.questions)):
                b = ttk.Button(
                    self.nav_frame,
                    text=str(i + 1),
                    width=3,
                    command=lambda idx=i: self.go_to_question(idx)
                )
                b.grid(
                    row=i // columns,
                    column=i % columns,
                    padx=2,
                    pady=2
                )
                self.nav_buttons.append(b)

            ttk.Button(
                body,
                text="Submit",
                command=self.confirm_submit
            ).pack(pady=8)

        ttk.Label(
            outer,
            text=(
                "Keyboard: 1–4 answer. "
                "Free-navigation modes: ← / →."
            ),
            style="Small.TLabel"
        ).pack(side="bottom")

    def render_question(self):
        q = self.questions[self.index]

        self.progress_label.config(
            text=f"Question {self.index + 1} / {len(self.questions)}"
        )

        # DO NOT show q["category"] here.
        self.question_label.config(
            text=q["question"]
        )

        for i, option in enumerate(q["options"]):
            label = f"{chr(65+i)})   {option}"

            if (
                self.free_navigation
                and self.answers[self.index] == option
            ):
                label = "✓ " + label

            self.option_buttons[i].config(
                text=label
            )

        if self.free_navigation:
            self.prev_btn.config(
                state=(
                    "normal"
                    if self.index > 0
                    else "disabled"
                )
            )
            self.next_btn.config(
                state=(
                    "normal"
                    if self.index < len(self.questions)-1
                    else "disabled"
                )
            )
            self.refresh_nav()

    def choose_option(self, option_index):
        if self.finished:
            return

        q = self.questions[self.index]
        selected = q["options"][option_index]
        self.answers[self.index] = selected

        # In Test de fallos, persistence happens immediately:
        # correct => remove it from the active mistake bank
        # wrong   => keep it in the active mistake bank
        if self.practice_kind == "exact":
            is_correct = selected == q["answer"]
            update_mistake_mastery(
                self.progress_data,
                q,
                is_correct
            )
            save_progress(self.progress_data)

            # Once every saved mistake has been answered once,
            # end the session automatically.
            if all(answer is not None for answer in self.answers):
                self.finish_test()
                return

            # Otherwise jump to the next unanswered mistake.
            total = len(self.questions)
            for step in range(1, total + 1):
                nxt = (self.index + step) % total
                if self.answers[nxt] is None:
                    self.index = nxt
                    self.render_question()
                    return

            return

        if not self.free_navigation:
            if self.index == len(self.questions)-1:
                self.finish_test()
            else:
                self.index += 1
                self.render_question()
        else:
            self.render_question()

    def previous_question(self):
        if self.free_navigation and self.index > 0:
            self.index -= 1
            self.render_question()

    def next_question(self):
        if (
            self.free_navigation
            and self.index < len(self.questions)-1
        ):
            self.index += 1
            self.render_question()

    def go_to_question(self, idx):
        if self.free_navigation:
            self.index = idx
            self.render_question()

    def refresh_nav(self):
        for i, button in enumerate(self.nav_buttons):
            marker = ""

            if self.answers[i] is not None:
                marker = "•"

            if i == self.index:
                marker = "▶"

            button.config(
                text=f"{marker}{i+1}"
            )

    def on_key(self, event):
        if self.finished:
            return

        if event.char in ("1", "2", "3", "4"):
            self.choose_option(
                int(event.char)-1
            )
            return

        if self.free_navigation:
            if event.keysym == "Left":
                self.previous_question()
            elif event.keysym == "Right":
                self.next_question()

    # --------------------------------------------------------
    # Timer
    # --------------------------------------------------------

    def update_timer(self):
        if self.finished or self.deadline is None:
            return

        remaining = max(
            0,
            int(math.ceil(
                self.deadline - time.monotonic()
            ))
        )

        mins, secs = divmod(
            remaining,
            60
        )

        self.timer_label.config(
            text=f"{mins:02d}:{secs:02d}"
        )

        if remaining <= 0:
            self.finish_test()
            return

        self.timer_job = self.after(
            200,
            self.update_timer
        )

    # --------------------------------------------------------
    # Scoring + saving
    # --------------------------------------------------------

    def confirm_submit(self):
        unanswered = sum(
            x is None
            for x in self.answers
        )

        message = "Submit now?"

        if unanswered:
            message += (
                f"\n\n{unanswered} question(s) "
                f"are still unanswered."
            )

        if messagebox.askyesno(
            "Submit",
            message
        ):
            self.finish_test()

    def finish_test(self):
        if self.finished:
            return

        self.finished = True

        if self.timer_job is not None:
            try:
                self.after_cancel(
                    self.timer_job
                )
            except Exception:
                pass
            self.timer_job = None

        correct = 0
        wrong = 0
        unanswered = 0

        breakdown = defaultdict(
            lambda: {
                "correct": 0,
                "wrong": 0,
                "unanswered": 0
            }
        )

        current_errors = []
        timestamp = time.strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        for q, answer in zip(
            self.questions,
            self.answers
        ):
            stats = ensure_category(
                self.progress_data,
                q["category"]
            )
            stats["last_seen"] = timestamp

            if answer is None:
                unanswered += 1
                stats["unanswered"] += 1
                breakdown[q["category"]]["unanswered"] += 1
                current_errors.append((q, answer))

                if self.practice_kind == "full":
                    record_exact_mistake(
                        self.progress_data,
                        q,
                        self.mode
                    )

            elif answer == q["answer"]:
                correct += 1
                stats["correct"] += 1
                breakdown[q["category"]]["correct"] += 1


            else:
                wrong += 1
                stats["wrong"] += 1
                breakdown[q["category"]]["wrong"] += 1
                current_errors.append((q, answer))

                if self.practice_kind == "full":
                    record_exact_mistake(
                        self.progress_data,
                        q,
                        self.mode
                    )

        score = correct - wrong
        attempted = correct + wrong
        accuracy = (
            100 * correct / attempted
            if attempted
            else 0
        )

        self.progress_data["attempts"].append({
            "timestamp": timestamp,
            "mode": self.mode,
            "kind": self.practice_kind,
            "score": score,
            "correct": correct,
            "wrong": wrong,
            "unanswered": unanswered,
            "accuracy": round(accuracy, 2),
            "questions": len(self.questions)
        })

        self.progress_data["attempts"] = (
            self.progress_data["attempts"][-500:]
        )

        save_progress(self.progress_data)

        self.show_results(
            score,
            correct,
            wrong,
            unanswered,
            accuracy,
            breakdown,
            current_errors
        )

    # --------------------------------------------------------
    # Results
    # --------------------------------------------------------

    def show_results(
        self,
        score,
        correct,
        wrong,
        unanswered,
        accuracy,
        breakdown,
        current_errors
    ):
        self.clear()

        outer = ttk.Frame(
            self,
            padding=25
        )
        outer.pack(
            fill="both",
            expand=True
        )

        ttk.Label(
            outer,
            text="Session complete",
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            outer,
            text=f"Saved persistently to {DATA_FILE.name}",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 12))

        row = ttk.Frame(outer)
        row.pack(fill="x", pady=8)

        metrics = [
            ("Score", score),
            ("Correct", correct),
            ("Wrong", wrong),
            ("Unanswered", unanswered),
            ("Accuracy", f"{accuracy:.1f}%")
        ]

        for col, (name, value) in enumerate(metrics):
            box = ttk.LabelFrame(
                row,
                text=name,
                padding=12
            )
            box.grid(
                row=0,
                column=col,
                padx=5,
                sticky="nsew"
            )
            row.columnconfigure(
                col,
                weight=1
            )

            ttk.Label(
                box,
                text=str(value),
                font=("Segoe UI", 18, "bold")
            ).pack()

        ttk.Label(
            outer,
            text="Breakdown",
            style="Header.TLabel"
        ).pack(anchor="w", pady=(15, 5))

        tree = ttk.Treeview(
            outer,
            columns=("cat", "c", "w", "u"),
            show="headings",
            height=min(9, len(breakdown))
        )

        tree.heading("cat", text="Type")
        tree.heading("c", text="✓")
        tree.heading("w", text="✕")
        tree.heading("u", text="—")

        tree.column("cat", width=300, anchor="w")
        tree.column("c", width=70, anchor="center")
        tree.column("w", width=70, anchor="center")
        tree.column("u", width=70, anchor="center")

        for category, data in breakdown.items():
            tree.insert(
                "",
                "end",
                values=(
                    category,
                    data["correct"],
                    data["wrong"],
                    data["unanswered"]
                )
            )

        tree.pack(fill="x", pady=(0, 14))

        remaining = len(
            active_mistakes(
                self.progress_data,
                self.mode
            )
        )

        ttk.Label(
            outer,
            text=f"Active saved mistakes remaining for this mode: {remaining}",
            style="Header.TLabel"
        ).pack(anchor="w", pady=(0, 8))

        controls = ttk.Frame(outer)
        controls.pack(fill="x")

        if remaining:
            ttk.Button(
                controls,
                text=f"Test de fallos ({remaining})",
                command=lambda: self.start_exact_mistakes(self.mode)
            ).pack(side="left", padx=(0, 7))

        if current_errors:
            ttk.Button(
                controls,
                text=f"Review this session ({len(current_errors)})",
                command=lambda: self.show_error_review(current_errors)
            ).pack(side="left", padx=7)

        ttk.Button(
            controls,
            text="Back to menu",
            command=self.show_home
        ).pack(side="right")

    # --------------------------------------------------------
    # Review screen
    # --------------------------------------------------------

    def show_error_review(self, errors):
        self.clear()

        outer = ttk.Frame(
            self,
            padding=20
        )
        outer.pack(
            fill="both",
            expand=True
        )

        ttk.Label(
            outer,
            text=f"Errors / unanswered ({len(errors)})",
            style="Title.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        canvas = tk.Canvas(
            outer,
            highlightthickness=0,
            bg="#f4f5f7"
        )

        scrollbar = ttk.Scrollbar(
            outer,
            orient="vertical",
            command=canvas.yview
        )

        inner = ttk.Frame(canvas)

        inner.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=inner,
            anchor="nw"
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )
        scrollbar.pack(
            side="right",
            fill="y"
        )

        for i, (q, answer) in enumerate(errors, 1):
            box = ttk.LabelFrame(
                inner,
                text=f"{i}. {q['category']}",
                padding=12
            )
            box.pack(
                fill="x",
                padx=5,
                pady=6
            )

            ttk.Label(
                box,
                text=q["question"],
                font=("Segoe UI", 12, "bold")
            ).pack(anchor="w")

            ttk.Label(
                box,
                text=(
                    f"Your answer: "
                    f"{answer if answer is not None else 'Unanswered'}"
                )
            ).pack(anchor="w", pady=(4, 0))

            ttk.Label(
                box,
                text=f"Correct answer: {q['answer']}"
            ).pack(anchor="w")

            ttk.Label(
                box,
                text=q["explanation"]
            ).pack(anchor="w", pady=(3, 0))

        ttk.Button(
            inner,
            text="Back to menu",
            command=self.show_home
        ).pack(anchor="w", pady=15)

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    def show_statistics(self):
        self.clear()

        outer = ttk.Frame(
            self,
            padding=24
        )
        outer.pack(
            fill="both",
            expand=True
        )

        header = ttk.Frame(outer)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Training statistics",
            style="Title.TLabel"
        ).pack(side="left")

        ttk.Button(
            header,
            text="Back",
            command=self.show_home
        ).pack(side="right")

        ttk.Label(
            outer,
            text="Categories are shown here only after training, never while solving.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(5, 12))

        tree = ttk.Treeview(
            outer,
            columns=("cat", "answered", "c", "w", "u", "acc"),
            show="headings",
            height=17
        )

        headings = [
            ("cat", "Category"),
            ("answered", "Answered"),
            ("c", "✓"),
            ("w", "✕"),
            ("u", "—"),
            ("acc", "Accuracy")
        ]

        for col, title in headings:
            tree.heading(col, text=title)

        tree.column("cat", width=300, anchor="w")
        tree.column("answered", width=90, anchor="center")
        tree.column("c", width=65, anchor="center")
        tree.column("w", width=65, anchor="center")
        tree.column("u", width=65, anchor="center")
        tree.column("acc", width=90, anchor="center")

        rows = []

        for category, stats in self.progress_data["category_stats"].items():
            c = stats.get("correct", 0)
            w = stats.get("wrong", 0)
            u = stats.get("unanswered", 0)
            answered = c + w
            accuracy = (
                100 * c / answered
                if answered
                else 0
            )

            rows.append(
                (
                    accuracy,
                    category,
                    answered,
                    c,
                    w,
                    u
                )
            )

        rows.sort(
            key=lambda x: (x[0], -x[2])
        )

        for accuracy, category, answered, c, w, u in rows:
            tree.insert(
                "",
                "end",
                values=(
                    category,
                    answered,
                    c,
                    w,
                    u,
                    f"{accuracy:.1f}%"
                )
            )

        tree.pack(
            fill="both",
            expand=True
        )

        ttk.Label(
            outer,
            text=(
                f"Active mistakes: "
                f"{len(active_mistakes(self.progress_data))} · "
                f"Saved sessions: "
                f"{len(self.progress_data['attempts'])}"
            ),
            style="Header.TLabel"
        ).pack(anchor="w", pady=(10, 3))

        ttk.Label(
            outer,
            text=f"JSON path: {DATA_FILE}",
            style="Small.TLabel"
        ).pack(anchor="w")

    def reset_progress(self):
        if not messagebox.askyesno(
            "Reset progress",
            "Delete all saved mistakes, statistics and session history?"
        ):
            return

        self.progress_data = fresh_progress()
        save_progress(self.progress_data)
        self.show_home()


if __name__ == "__main__":
    app = FlowSimulator()
    app.mainloop()
