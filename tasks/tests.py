from django.test import TestCase
from .scoring import score_task
from datetime import date, timedelta

class ScoringTests(TestCase):
    def test_overdue_is_highly_scored(self):
        t = {
            'title': 'Overdue',
            'due_date': (date.today() - timedelta(days=3)).isoformat(),
            'estimated_hours': 2,
            'importance': 5,
            'dependencies': []
        }
        r = score_task(t)
        self.assertTrue(r['score'] > 0)

    def test_low_effort_high_importance_beats_high_effort(self):
        a = {
            'title': 'Quick Win',
            'due_date': None,
            'estimated_hours': 1,
            'importance': 9,
            'dependencies': []
        }
        b = {
            'title': 'Big Project',
            'due_date': None,
            'estimated_hours': 20,
            'importance': 9,
            'dependencies': []
        }
        ra = score_task(a)
        rb = score_task(b)
        self.assertTrue(ra['score'] > rb['score'], f"{ra['score']} !> {rb['score']}")

    def test_completed_task_deprioritized(self):
        t = {'title': 'Done', 'completed': True}
        r = score_task(t)
        self.assertTrue(r['score'] < -1000)
