# COMP 440 HW3 write-up

Name: Oscar Reza Bautista

Type each answer after the `>` under its question. An answer can run over several lines, but a blank line
ends it: to start a new paragraph, put a line with just `>` between the two. In a table, fill every cell
of every numbered row. Claude may paste a program's output where a question asks for it, but never an
answer. The homework page ticks a step when every answer in its section is filled in.

## Learning goals

In this homework you will:

- Understand what makes a program an *agent*. You will study a language model that picks the next Wikipedia search query, reads the page that comes back, and decides when to stop.
- Gain hands-on experience with the loop around the model by writing it yourself: its tools, its instructions, and its limit of 12 lookups.
- Compare the agent with two simpler methods on your claims, and measure how effective each one is.
- Check the agent's evidence yourself, and decide whether accuracy alone is a fair measure of it.

For extra credit, in Part 3, you find out why the agent fails on your claims, make one change, and see where Wikipedia, which is written by its volunteer editors, is thin, out of date or wrong.

# Part 0: Set up and check one claim

## 0a. Get your copy running

There is nothing to write for this step except your name, after `Name:` at the top of this file.

## 0b. Ask the model to assess a claim without tools

What verdict did the model give (*supported*, *refuted* or *doesn't say*), and what reason did it give? Quote the lines of the output that show them.

> Verdict: doesn't say
> Explanation: I can't confirm from memory who composed "Persian Surgery Dervishes" or find a birth date for that composer in English Wikipedia, so I can't tell whether it supports or refutes the claim.

## 0c. Give it one search

Which Wikipedia page did it read? Quote the line of the output that shows it.

> Read “Persian Surgery Dervishes”.

Did that page settle the claim correctly? If not, why do you think the search led there?

> It did not because the search was limited to the information on the piece, but not the information on the composer, so the date of birth is still unknown.

## 0d. Run the agent and read its trace

In one or two sentences, how did the agent get from the claim to its verdict? Point to the trace entries by their numbers.

> The first two entries are about searching for the piece and read the article to find the author. Then the third and four entries are about mapping the composer's date of birth field with the value, so that the fifth entry uses what was read from 2 and 4 as evidence.

Which lookup would you have done differently, and how? If none, which one surprised you?

> I think the lookups make sense generally, although I was surprised by the intermediate lookup four, since I didn't understand exactly why it was needed.

Describe Wikidata briefly. Why may it be important to this task?

> It puts together a group of statements related to a Wikipedia page. It might be important for quick lookups, since it appears to be a key-value type of structure.

# Part 1: How the agent works

## 1a. Design the loop

Your loop should repeatedly call the model with the message history so far, and ask for its next step. It should check whether the model has given an answer yet. If not, it should make the lookups that step asks for, and add what they return to the history. It should also pay attention to whether the loop has reached its limit: a claim that runs out of lookups cannot be decided. One limit is set for you: 12 lookups for a claim.

The Background and an example outline are under 1a on the homework page, and in [instructions/part1.md](instructions/part1.md#1a-design-the-loop).

Write your outline of the loop in the code block: what it remembers, what it repeats, and every way it stops.

```
Make the initial call to the model.
Start the lookup count as zero.
Start a requests count to the number of lookups the model sent in the initial reply.

While lookup count plus the requests count is less or equal to the given lookup limit:
    If the reply was an answer, exit the loop.
    Increase the lookup count by the value of the requests count.
    Run all the lookups that the model asks for, storing the outputs.
    Ask the model again, giving the output of the previous lookups.
    Make the requests count equal as the number of lookups the model sent in the last reply, without including answers in that count.

If the final lookup was an answer, return the answer.
Else, return an answer with no verdict.
```

List each thing your loop remembers from one turn to the next, and say what would go wrong without it.

> My look remembers the number of lookups done so far. Without this, the response to a claim could take infinite lookups and would never end.
> It also remembers any output from a previous ask into the following one. Without this, it would lose context of what tools have been used before and what their output was.

Now open `reference_loop.py` and compare it with your loop. Describe one difference in implementation and the resulting effects on agent behavior.

> The agent behavior is the same in both loops, the difference is in the loop structure used.
> The reference loop adds to the total step counter within an inner `for` loop, while my implementation takes into account the length of the lookups within a reply and adds them to the total step count.
> My implementation requires exiting the while loop to accpet an answer or stop the talk, while the reference implementation does everything within the loop, which is cleaner.

## 1b. Be the agent

The claim: "Vic & Anthony's Steakhouse is located at the American casino that was combined with the California Club. The casino is owned by Landry's, Inc."

List your lookups, in order. Ask Claude to paste every column but the last from `runs/part1/lookups.jsonl`. Type "Why you chose it" yourself.

| # | Tool | What you asked for | Why you chose it |
|---|---|---|---|
| 1 | search | "California Club casino owner" | I want to know who owns the casino, maybe I find a page that lists that directly. |
| 2 | read | "California Club (casino)" | I believe the owner might be listed in the casino's page. |
| 3 | search | "The Golden Nugget casino owner" | The previous page read this casino, so I'll look up its page next. |
| 4 | read | "Golden Nugget Las Vegas" | The casino page might have some info on its owner. |
| 5 | search | "Vic & Anthony's Steakhouse" | Once the previous ideas were supported, now I want to confirm it from the steakhouse's page. |
| 6 | read | "Vic & Anthony's Stakehouse" | Reading the steakhouse's page, but I had a typo. |
| 7 | read | "Vic & Anthony's Steakhouse" | Fix the typo from before. |

What is your verdict on the claim, and which sentence or sentences from what you read is it based on?

> My verdict is "supported". I based it on the following claims:
> "Vic & Anthony's is an American steakhouse restaurant chain with locations in Downtown Houston, and inside the Golden Nugget Casinos in Las Vegas, Atlantic City and Lake Charles. Vic & Anthony's is owned and operated by Landry's, Inc.",
> "The Golden Nugget Las Vegas is a luxury hotel and casino located in downtown Las Vegas, Nevada, United States, on the Fremont Street Experience. The property is owned and operated by Landry's, Inc. It has 2,419 hotel rooms.", and
> "The California Club was combined into the Golden Nugget shortly after the purchase by Wynn."

## 1c. Watch the agent work

List the three traces you read closely. At least one should be a claim the agent got wrong (if it got any wrong).

| # | Claim (first few words) | Articles | Did it match the dataset's label? | Did it get there for a good reason? Why or why not |
|---|---|---|---|---|
| 1 | Four operas are among the artist who composed... | 2 | No | Not really, since it misread the second piece of evidence it cited.|
| 2 | Scotland holds both this landmark and... | 3 | Yes | Yes, because it kept looking for hints of the answer but found none. |
| 3 | This Singapore freestyle was referenced in the song... | 4 | No | No, it ran out of steps. |

Which trace did you find most interesting, and what did the agent do well or badly in it?

> The one about the "Singapore freestyle" was initially hard to read for me, so I was curious about how the agent interpreted it. I think it did a good job in looking for information on the producer and trying to pair Singapore with it. I also thought it was clever to look up Michael Phelps given that he has quite a lot of Olympic medals. 

## 1d. Write the agent's instructions

What changed in the agent's traces after you wrote your instructions? Give one claim as an example.

> Accuracy slightly improved, from 6 matches to 7 matches. My instructions guide the agent for making the claims as specific as possible, not looking for sub-queries when results are not found. For example, it looked for "Prelude for Clarinet in B-flat major", but never tried just "Prelude for Clarinet", which would have directed it to the composer and perhaps guide towards the correct verdict.
> My instructions also have no direction to look for relevant queries within the results of the `read`, which could have helped to point to the Carpentaria page in claim about the Port McArthur Tidal Wetlands System

## 1e. Start the full run, and predict

Predict the share of claims each version will get right (its verdict matches the dataset's label), as a percentage. A guess is fine; the reasons are what I grade.

| Version | 2 articles | 3 articles | 4 articles | Why you think so |
|---|---|---|---|---|
| No tools | Less than 30% | Less than 10% | Less than 5% | Since it is recovering everything from memory, I expect it to perform very poorly. |
| One search | About 50% | Less than 40% | Less than 20% | Given that it can make one search, it might be able to get the information needed in about half of the scenarios, but then I expect it's performance to drop considerably as more articles are needed. |
| Agent | About 65% | Less than 50% | Up to 40% | It should perform better than a single search, since it has some judgement on how to reason and what to look for. |

How many lookups will the agent make per claim, on average? Why?

> Around 7, it is close to the average number of lookups for the 12 development claims.

# Part 2: The agent against the baselines

## 2a. Compare accuracy

Ask Claude to paste the report of your full run, from `runs/part2/report.txt`, into the empty block below.

```
Share of claims where the verdict matched the label:

                          no-tools  one-search       agent
HoVer, 2 articles         20/34       16/34       19/34   
HoVer, 3 articles         23/33       17/33       25/33   
HoVer, 4 articles         18/33       17/33       21/33   
All                       61/100      50/100      65/100  

HoVer, supported          15/50        1/50       24/50   
HoVer, not supported      46/50       49/50       41/50   

Average per claim:

                         lookups   seconds
no-tools                     0.0       4.8
one-search                   2.0       4.8
agent                        5.3      10.0

1 runs gave no verdict (for example a refusal, or out of lookups). They count as wrong. The results viewer lists them on this run's page, under "Claims with no verdict, or that stopped with an error".
```

How do the results compare with your predictions? Where were you furthest off? Use the numbers from your run, by number of articles.

> My predictions were considerably more pessimistic, since I went as far as estimating less than 5% accuracy on the HoVer 4 articles for the no-tools, but the accuracy was of 18/33, which is over 50%.

Does the gap between the agent and the one-search baseline grow with the number of articles? What in the claims or the traces explains what you see?

> There is no clear relationship between the number of articles and the gap between the agent and the one-search baseline. For two articles, there is a gap of 3; for three articles, the gap is 8; but for four articles , the gap was 4. What remains consistent is that the agent performs better than the one-search across all article counts. 

The no-tools baseline read nothing. How did it do, and what does that tell you about these claims?

> It did way better than I was expecting, in fact, it perform overall better than the one-search baseline. This might suggest that the claims are in some way embedded into the training data of the LLM behind it. 

## 2b. Check the evidence yourself

Fill in one row for each of the first five claims in your full run, in the order of the claims file, where the agent's verdict is *supported* or *refuted*.

| # | Claim (first few words) | Agent's verdict | Matched the dataset's label? | Does the quoted evidence support that verdict? | Why or why not |
|---|---|---|---|---|---|
| 1 | Gregg Rolie and Rob Tyner...  | refuted | no | no | It states that Gregg Rolie is an American Keyboardist, and it seems that the American label throws it off. |
| 2 | Patrick Mercer was suspended...| refuted | no | partially | It misreads the fact that he was suspended and then resigned as if he had not been suspended at all; it is able to identify the other parts as supported. |
| 3 | Queen Medb of Connacht made... | supported | yes | no | It cites that the invasion was opposed by an Ulster hero, and that a dielect of Scot is spoken in the Ulster area; it assumes that the invasion took place in Ulster, which is not explicitly mentioned. |
| 4 | John McTiernan is the director... | refuted | yes | yes | It properly identifies that the director is correct, but there is missing mention of one of the purported star actors. |
| 5 | The Formula One World Champion... | refuted | no | yes | Correctly identifies that the winners of the 1963 Formula One World Championship and the Lombank Trophy of the same year are different people. |

Of the five, how many matched the dataset's label, and for how many of those does the quoted evidence support the verdict?

> Two matched the label, and the quoted evidence didn't completely support the veredict in either.

Is accuracy alone a good measure of this agent? Why or why not?

> It is clearly not, because the reasoning behind a given verdict could be erroneous, even if the verdict is correct. A good measure would pair the accuracy with some analysis of the given evidence.

# Part 3 (extra credit): Why the agent fails, and one change

## 3a. Sort the failures

Fill in one row for each of the first eight failures in your full run, rows 1 to 8 of the claims table for runs/part2 with "Result" in "The agent" box set to "does not match the dataset's label (any reason)". If you have fewer than eight, fill a row for each and delete the rest.

| Row | Claim (first few words) | Your label | The entry of the trace that shows it | Is the dataset's label right? (yes, no or can't tell) | Claude's label |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |

Where did you and Claude disagree, and who do you think is right?

>

Which kind of failure was most common? If no kind repeats, say which failure you will aim at in 3b, and why.

>

## 3b. Make one change

What did you change, and why did you expect it to help?

>

How many of your evaluation claims did the agent match before the change and after it? Which of your failures from 3a now match?

>

Quote one claim the agent matched before the change and not after it, if there is one, and say what you think happened. If there is none, say so.

>

## 3c. Write it up

What does the agent's loop add over one search, what does it cost, and when would you not use an agent for a job like this? Use your numbers from Part 2 and Part 3.

>

What did your claims show you about Wikipedia as a source? Where it was thin or wrong, why might that be, given who writes it?

>

Your numbers rest on 100 claims. Which of your conclusions would you trust on another 100 claims, which might be chance, and what would you measure to find out?

>
