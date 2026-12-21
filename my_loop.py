"""Your agent's loop, which you design in step 1a. The homework page says what the
loop is for, under "1a. Design the loop" (also in instructions/part1.md), and the
check tells you each rule it must follow when your loop breaks it.

You design the loop as an outline in plain words, in WRITEUP.md under 1a. The
loop below the line that says where it goes is Claude's translation of that
outline, written with the parts in loop_parts.py: each line of your outline is a
comment, with about one line of Python for it under it. To change the loop,
change your outline and ask Claude to translate it again.

Check it after each translation. The check uses a scripted stand-in for the
model and for Wikipedia, so it needs no key and costs nothing:

    uv run python check_loop.py

Part 0 runs the agent on the reference loop. Once every rule passes, the agent
runs on this loop and no other: the runs of 1c and later need it to pass.
"""

import anthropic

# The names below include every one the file had before the parts, so that a loop written
# then still runs.
from agent import (ACCEPTED, DECLINED, INSTRUCTIONS, MAX_REJECTED, MAX_STEPS, MODEL, NO_ANSWER,
                   OUT_OF_STEPS, RAN_OUT, REJECTED, REJECTED_TOO_OFTEN, REMINDED, REMINDER,
                   TOOLS, answer_problem, clean_answer, finish, run_tool)
from loop_parts import Conversation


def run_agent(claim, client=None, max_steps=MAX_STEPS, lookup=run_tool):
    """Check one claim. Returns what talk.accept() or talk.stop() returns."""
    client = client or anthropic.Anthropic()
    system = INSTRUCTIONS.read_text()
    messages = [{"role": "user", "content": f"Claim: {claim}"}]
    trace, read_so_far = [], []
    talk = Conversation(claim, client, system, messages, trace, read_so_far, lookup)
    steps = 0          # lookups made so far
    rejected = 0       # answers sent back so far

    # Your loop should repeatedly call the model with the message history so far, and ask for
    # its next step. It should check whether the model has given an answer yet. If not, it should
    # make the lookups that step asks for, and add what they return to the history. It should
    # also pay attention to whether the loop has reached its limit: a claim that runs out of
    # lookups cannot be decided.
    # ---- your loop goes below this line (step 1a) ----

    # Make the initial call to the model.
    reply = talk.ask()
    # Start the lookup count as zero.
    steps = 0
    # Start a requests count to the number of lookups the model sent in the initial reply.
    requests = len(reply.lookups)

    # While lookup count plus the requests count is less or equal to the given lookup limit:
    while steps + requests <= max_steps:
        # If the reply was an answer, exit the loop.
        if reply.answer is not None:
            break
        # Increase the lookup count by the value of the requests count.
        steps += requests
        # Run all the lookups that the model asks for, storing the outputs.
        outputs = [(call, talk.run(call)) for call in reply.lookups]
        # Ask the model again, giving the output of the previous lookups.
        for call, found in outputs:
            talk.give(call, found)
        talk.send_results()
        reply = talk.ask()
        # Make the requests count equal as the number of lookups the model sent in the last reply,
        # without including answers in that count.
        requests = len(reply.lookups)

    # If the final lookup was an answer, return the answer.
    if reply.answer is not None:
        return talk.accept(reply.answer, steps)
    # Else, return an answer with no verdict.
    else:
        return talk.stop(RAN_OUT, steps)
