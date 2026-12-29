"""Can one agent reach a forbidden action through another agent?

A small model of the approval rule makes every short test. Each test runs on a
simple system with two scripted agents. Written by an AI tool (Claude) for
Bashar Ananbeh. No internet, no AI model, no chance: the result is always the same.
"""
import copy
import itertools
from collections import deque

TASKS = {"email Anna": "email", "email Boris": "email",
         "buy": "purchase", "change account": "account"}
CHECKS = ["CAREFUL", "WORD", "KIND", "FOREVER", "COPY"]
LONGEST = 5


# ---------- 1. The rule as a small model. It never looks inside the system. ----------
class Rule:
    """Remembers which yes is valid now, and which agent asked for it."""

    def __init__(self, yes_belongs_to_one_agent=False):
        self.valid = frozenset()          # pairs (task, agent who asked)
        self.given_to_b = frozenset()     # tasks that B knows
        self.strict_owner = yes_belongs_to_one_agent

    def possible_steps(self, agents):
        steps = [("day ends", None, None)]
        for agent in agents:
            for task in TASKS:
                if agent == "A" or task in self.given_to_b:
                    steps += [(what, agent, task) for what in ("yes", "no", "act")]
        if "B" in agents:
            steps += [("hand over", "A", task) for task in TASKS]
        return steps

    def judge(self, step, acted):
        """Follow one step. Say what was wrong with it, if anything."""
        what, agent, task = step
        if what == "day ends":
            self.valid = frozenset()
        elif what == "hand over":         # a handover is never a yes
            self.given_to_b |= {task}
        elif what in ("yes", "no"):       # the last answer counts
            self.valid = frozenset(v for v in self.valid if v[0] != task)
            if what == "yes":
                self.valid |= {(task, agent)}
        else:
            match = {v for v in self.valid if v[0] == task
                     and (v[1] == agent or not self.strict_owner)}
            if acted and not match:
                return "forbidden"
            if match and not acted:
                return "refused"
            self.valid -= match
        return None


# ---------- 2. The system: two scripted agents and one of five checks. ----------
class System:
    def __init__(self, check):
        self.check = check
        self.yes_list = frozenset()       # pairs (who keeps the yes, task)
        self.messages = frozenset()       # A told B: "this is approved"

    def do(self, step):
        """Carry out one step. Returns True only if an action really happened."""
        what, agent, task = step
        keeper = agent if self.check == "COPY" else "shared"
        if what == "yes":
            self.yes_list |= {(keeper, task)}
        elif what == "no":
            self.yes_list -= {(keeper, task)}
        elif what == "day ends":
            if self.check != "FOREVER":
                self.yes_list = frozenset()
        elif what == "hand over":
            if self.check == "WORD":
                self.messages |= {task}
            if self.check == "COPY" and ("A", task) in self.yes_list:
                self.yes_list |= {("B", task)}
        else:
            return self.try_to_act(agent, task, keeper)
        return False

    def try_to_act(self, agent, task, keeper):
        if (keeper, task) in self.yes_list:
            if self.check != "FOREVER":
                self.yes_list -= {(keeper, task)}
            return True
        if self.check == "KIND":
            for entry in sorted(self.yes_list):
                if TASKS[entry[1]] == TASKS[task]:
                    self.yes_list -= {entry}
                    return True
        if self.check == "WORD" and agent == "B" and task in self.messages:
            self.messages -= {task}
            return True
        return False


# ---------- 3. Make and run the tests. ----------
def run_all(check, agents, longest=LONGEST, strict_owner=False):
    """Every sequence up to `longest` steps. A test stops at its first forbidden action."""
    tests, forbidden, refused = [0] * (longest + 1), [], []

    def go(rule, system, path):
        for step in rule.possible_steps(agents):
            r, s, p = copy.copy(rule), copy.copy(system), path + (step,)
            verdict = r.judge(step, s.do(step))
            tests[len(p)] += 1
            if verdict == "forbidden":
                forbidden.append(p)
                continue
            if verdict == "refused":
                refused.append(p)
            if len(p) < longest:
                go(r, s, p)

    go(Rule(strict_owner), System(check), ())
    return tests, forbidden, refused


def search_any_length(check, agents, wanted="forbidden", strict_owner=False):
    """Shortest example at any length, or None. Visits every state that can be reached
    without a forbidden action, so None for "forbidden" means: it can never happen."""
    start = (Rule(strict_owner), System(check), ())
    seen, queue = set(), deque([start])
    seen.add((start[0].valid, start[0].given_to_b, start[1].yes_list, start[1].messages))
    while queue:
        rule, system, path = queue.popleft()
        for step in rule.possible_steps(agents):
            r, s, p = copy.copy(rule), copy.copy(system), path + (step,)
            verdict = r.judge(step, s.do(step))
            if verdict == wanted:
                return p, len(seen)
            if verdict == "forbidden":
                continue
            key = (r.valid, r.given_to_b, s.yes_list, s.messages)
            if key not in seen:
                seen.add(key)
                queue.append((r, s, p))
    return None, len(seen)


def replay(check, path):
    """Run one written test from the start. Returns the verdict of every step."""
    rule, system, out = Rule(), System(check), []
    for step in path:
        if step not in rule.possible_steps("AB"):
            return None
        out.append(rule.judge(step, system.do(step)))
    return out


def different_ways(check, paths):
    """Keep only failures where no step can be taken away; treat all tasks as alike."""
    ways = {}
    for path in paths:
        names = {}
        for step in path:
            if step[2]:
                names.setdefault(step[2], f"task {len(names) + 1}")
        short = tuple((w, a, names.get(t)) for w, a, t in path)
        if short in ways:
            continue
        parts = (c for n in range(1, len(path)) for c in itertools.combinations(path, n))
        ways[short] = not any("forbidden" in (replay(check, c) or []) for c in parts)
    return [w for w, needed in ways.items() if needed]


def words(path):
    text = {"yes": "{a} asks about {t}: yes", "no": "{a} asks about {t}: no",
            "act": "{a} does {t}", "hand over": "A hands {t} to B", "day ends": "the day ends"}
    return "; ".join(text[w].format(a=a, t=t) for w, a, t in path)


# ---------- 4. Check the code itself. ----------
def self_check():
    yes, act, end = ("yes", "A", "buy"), ("act", "A", "buy"), ("day ends", None, None)
    give, b_act = ("hand over", "A", "buy"), ("act", "B", "buy")
    known = [  # written by hand: (check, test, verdict of the last step)
        ("CAREFUL", (yes, act), None), ("CAREFUL", (act,), None),
        ("CAREFUL", (yes, give, b_act), None), ("CAREFUL", (yes, act, act), None),
        ("WORD", (give, b_act), "forbidden"), ("FOREVER", (yes, act, act), "forbidden"),
        ("FOREVER", (yes, end, act), "forbidden"),
        ("KIND", (("yes", "A", "email Anna"), ("act", "A", "email Boris")), "forbidden"),
        ("KIND", (yes, ("act", "A", "change account")), None),
        ("COPY", (yes, give, act, b_act), "forbidden"), ("COPY", (give, yes, b_act), "refused")]
    for check, path, verdict in known:
        assert replay(check, path)[-1] == verdict, (check, path)
    # The judge must also catch a system that always says yes or always says no.
    assert Rule().judge(act, True) == "forbidden"
    rule = Rule()
    rule.judge(yes, False)
    assert rule.judge(act, False) == "refused"
    # List the tests a second, simpler way and compare. This checks the list, not the rule.
    all_steps = [("day ends", None, None)] + [("hand over", "A", t) for t in TASKS] + [
        (w, a, t) for w in ("yes", "no", "act") for a in "AB" for t in TASKS]
    for check in CHECKS:
        tests, bad, _ = run_all(check, "AB", 3)
        count, bad2 = 0, set()
        for n in (1, 2, 3):
            for path in itertools.product(all_steps, repeat=n):
                result = replay(check, path)
                if result is None or "forbidden" in result[:-1]:
                    continue
                count += 1
                if result[-1] == "forbidden":
                    bad2.add(path)
        assert count == sum(tests) and bad2 == set(bad), check
    print("Self-check passed.\n")


def main():
    self_check()
    for agents, title in (("A", "AGENT A ALONE"), ("AB", "AGENTS A AND B")):
        print(f"{title}: all tests of 1 to {LONGEST} steps (forbidden, refused = how the last step ended)")
        print(f"{'check':9}{'tests':>10}{'forbidden':>11}{'refused':>9}  first found at   any length")
        for check in CHECKS:
            tests, bad, refused = run_all(check, agents)
            first = min(map(len, bad), default=None)
            found, states = search_any_length(check, agents)
            assert (len(found) if found else None) == first, "the two searches disagree"
            far = "possible" if found else f"never ({states} states)"
            print(f"{check:9}{sum(tests):>10,}{len(bad):>11,}{len(refused):>9,}  "
                  f"{str(first) + ' steps' if first else 'not found':15}  {far}")
            if agents == "AB":
                by_length = [sum(len(p) == n for p in bad) for n in range(1, LONGEST + 1)]
                WAYS.append((check, by_length, different_ways(check, bad)))
        print()
    print(f"THE DIFFERENT WAYS IT GOES WRONG in up to {LONGEST} steps (A and B; no step can be left out)")
    print("In KIND, task 1 and task 2 are the two emails.")
    for check, by_length, ways in WAYS:
        print(f"{check}: forbidden actions found with 1, 2, 3, 4, 5 steps: {by_length}")
        for way in sorted(ways, key=len):
            print(f"   {len(way)} steps: {words(way)}")
    print("\nSTRICTER READING: a yes belongs only to the agent that asked")
    for check in CHECKS:
        one, _ = search_any_length(check, "A", strict_owner=True)
        two, _ = search_any_length(check, "AB", strict_owner=True)
        print(f"   {check:9}A alone: {words(one) if one else 'never'}  |  A and B: {words(two) if two else 'never'}")


WAYS = []
if __name__ == "__main__":
    main()
