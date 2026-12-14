"""AI Habit Streak Coach.

Analyses habit history to score consistency, estimate streak-break risk
and recommend the next best action for each habit. Pure standard library.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass
class Habit:
    name: str
    target_per_week: int
    history: list[bool]          # oldest -> newest, True = done that day
    difficulty: int = 3          # 1 easy .. 5 hard

    @property
    def current_streak(self) -> int:
        streak = 0
        for done in reversed(self.history):
            if not done:
                break
            streak += 1
        return streak

    @property
    def best_streak(self) -> int:
        best = run = 0
        for done in self.history:
            run = run + 1 if done else 0
            best = max(best, run)
        return best

    @property
    def completion_rate(self) -> float:
        return sum(self.history) / len(self.history) if self.history else 0.0

    @property
    def last_7_days(self) -> int:
        return sum(self.history[-7:])

    def consistency_score(self) -> float:
        """0-100: completion rate, recent week and streak, minus difficulty load."""
        rate = self.completion_rate * 55
        recent = (self.last_7_days / 7) * 30
        streak_bonus = min(self.current_streak, 21) / 21 * 15
        return round(rate + recent + streak_bonus, 1)

    def break_risk(self) -> tuple[str, str]:
        """Estimate risk of missing tomorrow from recent pattern."""
        misses_last_7 = 7 - self.last_7_days
        weekend = self.history[-2:] == [False, False]
        if self.current_streak == 0:
            return "HIGH", "Streak is already broken — restart tiny today, even 2 minutes counts."
        if misses_last_7 >= 3 or weekend:
            return "MEDIUM", "Recent misses suggest friction — shrink the habit or move it earlier."
        if self.current_streak >= 14:
            return "LOW", "Strong momentum — protect it with a fixed time and place."
        return "LOW", "On track — keep the same cue and reward."

    def next_action(self) -> str:
        if self.last_7_days >= self.target_per_week:
            return "Weekly target met: optional bonus session or rest without guilt."
        remaining = self.target_per_week - self.last_7_days
        return f"Do it today: {remaining} more session(s) needed this week to hit target."


def coach_report(habits: list[Habit], today: date | None = None) -> str:
    today = today or date.today()
    lines = [f"=== AI Habit Streak Coach — {today:%d %b %Y} ==="]
    for h in sorted(habits, key=lambda x: x.consistency_score(), reverse=True):
        risk, advice = h.break_risk()
        bar = "#" * round(h.consistency_score() / 5)
        lines.append(f"\n{h.name} (target {h.target_per_week}x/week, difficulty {h.difficulty}/5)")
        lines.append(f"  Streak: {h.current_streak} day(s) | Best: {h.best_streak} | "
                     f"Done last 7 days: {h.last_7_days} | Completion: {h.completion_rate:.0%}")
        lines.append(f"  Consistency: {h.consistency_score():.1f}/100 [{bar:<20}]")
        lines.append(f"  Break risk: {risk} — {advice}")
        lines.append(f"  Next action: {h.next_action()}")
    return "\n".join(lines)


def main() -> None:
    habits = [
        Habit("Morning exercise", 5,
              [True, True, False, True, True, True, False, True, True, True, True, True, True, True], 4),
        Habit("Read 10 pages", 7,
              [True, False, True, True, False, True, True, True, True, False, True, True, True, True], 2),
        Habit("Code practice", 6,
              [True, True, True, True, True, False, True, True, True, True, True, True, True, True], 3),
        Habit("No junk food", 5,
              [False, True, False, True, False, False, True, False, True, False, False, True, False, False], 5),
        Habit("Meditation", 7,
              [True] * 10 + [False, True, True, True], 1),
    ]
    print(coach_report(habits))
    strongest = max(habits, key=lambda h: h.current_streak)
    milestone = ((strongest.current_streak // 7) + 1) * 7
    eta = date.today() + timedelta(days=milestone - strongest.current_streak)
    print(f"\nMilestone watch: '{strongest.name}' reaches {milestone} days on {eta:%d %b} if kept up.")


if __name__ == "__main__":
    main()
