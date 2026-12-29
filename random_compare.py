"""How often does ONE random test find each fault? Exact answer, no sampling.

A random test picks each next step with equal chance from the possible steps.
Uses the model and system of approval_rule.py. Written by an AI tool (Claude).
"""
import copy
import math
from collections import defaultdict
from fractions import Fraction

from approval_rule import CHECKS, Rule, System


def chance(check, agents, steps):
    """Chance that a random test of this many steps meets a forbidden action."""
    now, found = {(): (Rule(), System(check), Fraction(1))}, Fraction(0)
    for _ in range(steps):
        new, states = defaultdict(Fraction), {}
        for rule, system, p in now.values():
            options = rule.possible_steps(agents)
            for step in options:
                r, s = copy.copy(rule), copy.copy(system)
                if r.judge(step, s.do(step)) == "forbidden":
                    found += p / len(options)
                    continue
                key = (r.valid, r.given_to_b, s.yes_list, s.messages)
                new[key] += p / len(options)
                states[key] = (r, s)
        now = {k: (*states[k], new[k]) for k in new}
    assert found + sum(new.values()) == 1      # no chance got lost
    return found


if __name__ == "__main__":
    # By hand: WORD in 2 steps = hand over (4 of 17), then B acts on that task (1 of 20).
    assert chance("WORD", "AB", 2) == Fraction(4, 17) * Fraction(1, 20)
    print("Self-check passed.\n")
    print("Random tests, A and B. 'needed' = random tests for a 95% chance to find the fault.")
    print(f"{'check':9}{'5 steps':>10}{'needed':>8}{'10 steps':>11}{'needed':>8}{'20 steps':>11}{'needed':>8}")
    for check in CHECKS:
        row = f"{check:9}"
        for steps, width in ((5, 10), (10, 11), (20, 11)):
            p = float(chance(check, "AB", steps))
            need = math.ceil(math.log(0.05) / math.log(1 - p)) if p else "never"
            row += f"{p:>{width}.3%}{need:>8}"
        print(row)
