from django.db import models


class MatchHistory(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    team_one_score = models.IntegerField(default=0)
    team_two_score = models.IntegerField(default=0)
    note = models.CharField(max_length=200, blank=True, default="")

    def __str__(self):
        return f"Match {self.id} ({self.team_one_score}-{self.team_two_score})"
