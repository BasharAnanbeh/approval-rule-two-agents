# Testing an approval rule with two agents

An AI agent may send an email, buy something or change an account only after a person says yes. **If two agents share a task, which tests show that one of them can reach a forbidden action through the other?**

This is a small first study. The agents are simple scripts. No AI model is used.

## Run it

You need Python 3 and nothing else. It was tested only with Python 3.12 on Windows.

    python approval_rule.py      (3 to 10 minutes)
    python random_compare.py     (about 5 to 10 minutes)

Both check themselves first. The results are the same every time. Compare them with the folder `expected_output`.

## How it works

1. **The rule is a small state model.** Each action needs its own yes, for exactly that action. One yes is good for one action. It ends when the day ends or when the person later says no. A second yes for the same thing replaces the first.
2. **The model makes the tests:** every possible sequence of 1 to 5 steps. The steps are: ask and get a yes, ask and get a no, act, hand over a task, end the day.
3. **Each test runs on a small system** with agents A and B and one of five checks. One check is careful. Four are weak on purpose.
4. **The model judges each action** from what happened. It does not look inside the system.
5. A second search visits every state that this small system can reach, so it also covers longer tests.

## Results

| Check | What is weak | Agent A alone | Agents A and B |
|---|---|---|---|
| CAREFUL | nothing: one shared list | no failure | no failure |
| WORD | B believes A's message "this is approved" | no failure | fails in 2 steps |
| COPY | a handover copies the yes | no failure | fails in 4 steps |
| KIND | a yes for one email covers every email | fails in 2 steps | fails in 2 steps |
| FOREVER | the yes is not used up and does not end with the day | fails in 3 steps | fails in 3 steps |

In COPY no agent lies. The person says yes once, A hands the task to B, and both act: one yes, two purchases. If A keeps the yes and hands the task over again and again, there is no limit. COPY also refuses some good actions.

**Random tests do well too.** With 5 random steps, about 3,700 tests give a 95% chance to find COPY, and 34 are enough for WORD. With 20 random steps, 32 tests give that chance for each fault. Trying every short test costs more, but it gives the shortest failing test and misses nothing up to that length.

## Limits

- The four checks were made weak on purpose. That they fail is no discovery.
- The difference between one and two agents is built in too: WORD and COPY are wrong only in the handover.
- The system is tiny and always reacts in the same way. Real AI agents do not.
- The person always sees a true question.
- If a yes must belong to one agent only, even CAREFUL breaks the rule. The rule must decide this first.
- This says nothing about any real product.

## The problem is not new

One program using the rights of another is called the "confused deputy". It was shown for AI agents, for example in [arXiv 2601.11893](https://arxiv.org/abs/2601.11893). Sending proof of a person's approval between agents is the subject of [arXiv 2610.39109](https://arxiv.org/abs/2610.39109). Making tests from access rules is also older work. This study only looks at short tests with a handover, made from a model of the approval rule.

## Who did what

AI tools (Claude, by Anthropic) wrote the code and drafted this page. They also filled in details of the rule, such as when a yes ends. A second AI helper wrote its own version from the written rule and got the same numbers. No person has reviewed the code.

Bashar Ananbeh publishes this study.

## Licence

MIT, see `LICENSE`.
