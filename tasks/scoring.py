from datetime import date, datetime
from typing import Dict, Any
import math

WEIGHT_IMPORTANCE = 1.6
WEIGHT_URGENCY = 1.2
WEIGHT_EFFORT = -0.9
WEIGHT_DEPENDENCY = -2.0

EFFICIENCY_BONUS_FACTOR = 0.8
EFFICIENCY_CAP = 10.0

def parse_date(d):
    if d is None:
        return None
    if isinstance(d, date):
        return d
    if isinstance(d, datetime):
        return d.date()
    try:
        return datetime.fromisoformat(d).date()
    except Exception:
        return None

def days_until(due_date, today=None):
    today = today or date.today()
    if due_date is None:
        return None
    return (due_date - today).days

def score_task(task: Dict[str, Any], today: date = None) -> Dict[str, Any]:
    today = today or date.today()
    title = task.get('title', '<no title>')
    importance = float(task.get('importance', 5))
    importance = max(1.0, min(10.0, importance))

    est_hours = float(task.get('estimated_hours', 1))
    est_hours = max(0.0, est_hours)

    due_date = parse_date(task.get('due_date'))
    d_until = days_until(due_date, today) if due_date else None

    if d_until is None:
        urgency_score = 1.0
        urgency_text = 'no due date'
    else:
        if d_until < 0:
            urgency_score = 10.0 + min(20.0, abs(d_until))
            urgency_text = f'overdue by {abs(d_until)} day(s)'
        else:
            urgency_score = max(0.0, 10.0 * (1.0 / (1.0 + (d_until / 7.0))))
            urgency_text = f'due in {d_until} day(s)'

    if est_hours <= 0:
        effort_factor = 1.0
    else:
        effort_factor = 1.0 / (1.0 + math.log1p(est_hours))

    effort_text = f"{est_hours}h estimated"

    dependencies = task.get('dependencies') or []
    if isinstance(dependencies, dict):
        dependencies = list(dependencies.values())
    has_deps = len(dependencies) > 0
    dep_penalty = WEIGHT_DEPENDENCY if has_deps else 0.0

    completed = bool(task.get('completed', False))
    if completed:
        return {'score': -9999.0, 'explanation': 'Task already completed', 'raw': {}}

    if est_hours > 0:
        ratio = importance / est_hours
    else:
        ratio = importance * 2.0
    efficiency_bonus = min(EFFICIENCY_CAP, EFFICIENCY_BONUS_FACTOR * ratio)

    score = (
        WEIGHT_IMPORTANCE * importance
        + WEIGHT_URGENCY * urgency_score
        + WEIGHT_EFFORT * effort_factor
        + dep_penalty
        + efficiency_bonus
    )

    explanation = (
        f"importance={importance}, urgency={urgency_text} (u={urgency_score:.2f}), "
        f"effort={effort_text} (f={effort_factor:.2f}), efficiency_bonus={efficiency_bonus:.2f}, "
        f"dependencies={'yes' if has_deps else 'no'}"
    )

    return {
        'score': round(score, 4),
        'explanation': explanation,
        'raw': {
            'importance': importance,
            'urgency_score': round(urgency_score, 4),
            'effort_factor': round(effort_factor, 4),
            'efficiency_bonus': round(efficiency_bonus, 4),
            'dep_penalty': dep_penalty,
        },
    }
