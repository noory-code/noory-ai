<!-- English draft. Made from ../v2/appendix-c-shared-instructions.md at commit a5623619. Words and voice: terms-and-voice.md -->
# Appendix C. Instructions shared by several people

> This appendix has no date on it, because I've kept only methods that don't lean on a particular model or tool. How to put them into files, and how to design agents, is in appendix B (B.5, B.6).

### In this appendix
- How to actually do "same word, same meaning", from chapter 7, as a team
- How to write down the order you think in, and decide who judges at each step
- Seven steps to follow from start to finish, and the finished page
- A six-layer map to use when you look at the whole organization
- A record of trying it once in the workspace where this book is made, and what was corrected because of it

---

## C.0 When you need this appendix

Most of this book has been about one person using one set of instructions. If you have only one, you can skip this appendix. What decides it isn't the number of people but **the number of places that receive instructions**. Even if you work alone, if the work you've given to AI is split into several steps, and the result of one step becomes the material for a step that reads different instructions, then everything this appendix deals with happens to you just the same. If even one of these three sounds familiar, read on.

- You ask the same thing, and each set of instructions gives a different number.
- Meetings spend more time on "what did that word mean again?" than on conclusions.
- The result of one set of instructions becomes the material for another.

This appendix turns one sentence from chapter 7 into a method.

> **Divide the work by responsibility, and agree on the words that cross over between the parts.**

The method here has been tried once, in the workspace where this book is made. With one result, five of the seven steps were done (steps 1 to 4 and step 6), and with a second result only the steps up to 4. **Steps 5 and 7 haven't been tried.** The place it was tried in is one where a single person works with several AI sessions. It has never been run to the end in an organization with several people. And both the side that searched and the side that compared were AI models of the same family, not people. So please read it as a starting point to try out and correct, not as the right answer. The record of the trial is in C.7.

For the explanations I keep using the side-dish subscription company from chapter 7. **The company and the numbers are made up.**

---

## C.1 Shared words

If you skipped chapter 7, this is all you need to know. Three teams at this company used the same words, "lost customers", in different meanings: customers whose deliveries stopped (120), customers who asked about canceling (60), and customers who canceled (45). So three AI reports were all accurate, and the numbers were different. And of the 120, 75 hadn't left at all. They had pressed "Take a break".

The only words you need to agree on are the ones that get a "yes" to both questions.

1. Does it **cross over** from one person's work to another's?
2. If its meaning changed, would **a decision or a number change**?

Write down the words you picked as word agreements, with the meaning, the "not this" line, the reason, and who decided (7.4). That leaves one question. Where do you find the words that cross over? You'll see them once you write down the order of the work.

---

## C.2 The order you think in: the thinking sequence

In this book, a **thinking sequence** is a set of notes on what to think about and judge in a piece of work, and in what order. An **action item** is something you do once and are done with. The two differ like this.

| | Thinking sequence | Action item |
| --- | --- | --- |
| What it is | The order in which to think and judge | A concrete piece of work to do |
| Nature | Used again and again, and improved | Done once and finished |
| How it's judged | By whether it has got better | By whether it's finished or not |
| Example | "The order we think in when we want to lose fewer customers" | "Send a message to this month's lost customers" |

The side-dish company's "order we think in when we want to lose fewer customers" looks like this.

| Step | The question to answer | Who judges | What gets handed over to the next |
| --- | --- | --- | --- |
| 1 | Who left? | Finance | The number of lost customers, and a list |
| 2 | Why did they leave? | Customer support | Three reasons, and the customer questions behind them |
| 3 | What could we try? | Marketing | Two different ways, and what they cost |
| 4 | Which one do we do? | CEO | What was chosen, and why |
| 5 | Did it work? | Finance | The number counted again in the same meaning, and what to change next time |

At each step, AI collects the material and makes the draft. People only have to do their part, the one in the "who judges" column. When you write down the order, check four things. Most of them come from the four questions in the main chapters.

- Does each step answer **one question**? (chapter 2)
- Can you see **who judges**? (chapters 3 and 4)
- Looking at what is handed over, can you say **whether it's good enough or not**? (chapter 5)
- Can **the next step start** with only what the step before handed over? (8.5)

If you've given the judging at a step to AI, write that in this column too, for example when an AI other than the one that made the thing reviews it. Then add one more thing: **who gets what it can't settle**. At the end of that chain there has to be a person (C.3, C.6).

### Where to divide, and the words that cross over

You divide the steps **where the person who holds the standards changes**. You don't divide because AI can't do it in one go. Finance has to watch when the money stops, and customer support has to watch for the moment when someone can still be kept, so their standards differ, and so do the steps.

But the place where the standards change is also a place where the meanings of words easily split. So that is where to look for the words to agree on. **The words that appear in the column "what gets handed over to the next"** are your candidates. In the table above, that's "lost customers". Words that people use only inside their own step can stay as they are.

Don't look only at that column, though. Words that say who the "who judges" column refers to, or when the work starts, also cross over between steps. In the one trial, three of the ten words that had actually split were of that kind (C.7).

So do words come first, or the order? To **run** the work in order, the words have to agree first. "Who left?" is a question you can't answer without the meaning of "lost". But which words have split is something you usually **discover** while writing down the order. Don't try to settle all the words before you start. Write a rough order, agree on the words that catch, and then run it.

---

## C.3 Who holds the judgment?

When several work together, there are three seats.

| Seat | Who | What they do | At the side-dish company |
| --- | --- | --- | --- |
| **Step lead** | A person | Decides what to think about and why, and makes the judgment at their own step | The people in charge of finance, customer support and marketing |
| **AI worker** | AI | Collects, makes and checks, and knows when to pass things to a person | The AI at each step |
| **Overall lead** | A person | Answers for what happens between the steps. Decides the order, the meanings of words that cross over, and the outcome when things collide | CEO |

"Humans steer. Agents execute." is something the industry says too (OpenAI, February 2026). I'll add just one thing. **The overall lead is a person as well.** I'm not talking about a setup that ties several agents together automatically (the cost and limits of that are in appendix B.4 and B.6). Connecting the steps comes down to deciding whose judgment gets used where, and only a person can answer for how that turns out.

Word agreements need owners too. For words inside one step, let that step's lead decide. For words that cross over, let the overall lead decide. It has to be clear who may correct them, or they can't be changed when they need to be.

### When things collide

When teams collide, first work out what kind of collision it is. Check in this order, from the top.

| Kind | What it is | How to resolve it |
| --- | --- | --- |
| **Different meanings** | The same word is being used for different things | Split the name (7.4) |
| **Duplication** | Two goals aim at the same result | Merge them |
| **Dependency** | One goal is waiting for the result of another | Settle the order (C.2) |
| **Real conflict** | Two goals truly pull in opposite directions | Settle it by the order of your core values (3.4) |

There's a reason words are at the top. If the meanings differ, you end up setting priorities over a conflict that doesn't exist. The other way around, an argument that is still there after you've agreed on the words is a real one (7.5). At the side-dish company, "do we send paused customers a coupon or not?" was one of those. Words won't solve it. Someone has to decide what comes first.

---

## C.4 Doing it from start to finish

Now let's go through the whole thing once. You don't need much preparation. One document, and one meeting of the people involved in the work, is enough to start.

**Step 1. Pick one result.** Choose one that involves two or more sets of instructions and has gone wrong at least once lately. One result, not the whole company.

→ The side-dish company: the lost-customer report it makes every quarter.

**Step 2. Write down, in order, the questions that lead there.** The question, who judges, what gets handed over to the next. Fill in just those three columns.

→ The five-row table in C.2.

**Step 3. Find the words that have split.** Collect the instructions each person has been using and, if there are any, the latest results made with them, and give them to AI. AI is good at finding. Choosing is for people.

> Below are the instructions three teams each use, and the latest results made with them. Please find places where the same word is used in different meanings, and words used without saying what they mean. For each word, write how the meanings differ and which numbers or decisions change because of that. For each word, give the document and the place where each use appears. If you can see in the results that a number or a decision actually came out different, mark that separately, and list the biggest differences first. Don't choose which meaning is right. We'll decide that.

→ Two words had split: "lost customers" and "top customers".

In practice, far more come up. Six sets of instructions once gave close to twenty (C.7). Don't be alarmed. Filter them in the next step. Not trying to define everything is the whole point of this appendix.

Among what you find, set aside anything like "the same rule is written in two places, and they differ". There it isn't the meaning of a word that split. A copy has gone stale, and a word agreement won't solve it. Send those to step 5 of appendix D (change copies into pointers).

**Step 4. Filter, and write the agreements.** First keep **the words that have actually thrown off a number or a decision lately**. Then look for words that cross the table from step 2 (what is handed over, who judges, when it starts) and that would change a decision if their meaning changed. If there are still many left, do only the first group.

If you can't decide which meaning to go with, have AI try each one on past results: "If this had been the meaning, how would last time's numbers have been different?" Choosing is still up to you.

→ "Top customers" doesn't cross over in the lost-customer report, so they left it alone. For "lost customers", they tried last quarter: counting cancellations gave 45, and counting stopped deliveries gave 120. They split the name and wrote three agreements: "lost customers", "paused customers" and "customers who asked about canceling". Leave out the last one, and the customers who asked and then changed their minds disappear from the report, along with the work customer support did to keep them (the case against, in chapter 7).

Mixed in there may be words that don't settle even with a meaning written down. For those, instead of a word agreement, write a default and who looks over the judgments (7.4).

**Step 5. Settle the arguments that are left.** Differences of opinion that are still there after you've agreed on the words are the real ones. Write down what comes first and why, and who gives the final approval. Also write **what would tell you this decision was wrong**, and who looks for that, and when. If it's only written down and nobody looks, it might as well not be there.

→ "Respecting what customers chose themselves comes before this quarter's sales." So they decided not to send paused customers the coupon. If more and more paused customers don't come back, they'll take the decision to be wrong, and finance will count them every quarter.

**Step 6. Put it on one page, and only point to it from the instructions.**

```markdown
# Losing fewer customers: our shared page

## Shared words
- Lost customers: customers who canceled their subscription this quarter. Paused customers aren't included.
- Paused customers: customers who pressed "Take a break" and stopped only the deliveries. Their subscription is still active.
- Customers who asked about canceling: customers who asked about canceling this quarter. Includes those who changed their minds and stayed.

Reason: what we do is different for people who left, people taking a break, and people we can still keep.
Decided by: the CEO

## The order we think in
1. Who left? Finance → the number of lost customers, and a list
2. Why did they leave? Customer support → three reasons, and the questions behind them
3. What could we try? Marketing → two ways, and what they cost
4. Which one do we do? CEO → what was chosen, and why
5. Did it work? Finance → the number counted again in the same meaning

## If things collide
Respecting what customers chose themselves comes before this quarter's sales.
Reason: paused customers are people who have left themselves a way to come back.
What would tell us this is wrong: more and more paused customers don't come back. Who looks: Finance, every quarter.

## Final approval
Sending coupons, and the cost: the CEO

## Changes
- (date) Took paused customers out of lost customers. We nearly sent a coupon to 75 people who had never left.
```

Each team's instructions need only two more lines.

> For what words mean and the order of steps, please follow the attached "Losing fewer customers: our shared page". At the very end of the result, say which meaning of "lost customers" you counted by, and for what period.

**Step 7. Run it once, and open it again.** When it's over, ask three things. Could the next step start right away with what was handed over? Was there anything the agreed words couldn't cover? **Was there a meaning somebody settled on the spot while running it, and if so, did it get written on the page?**

The third question is easy to miss. If a meaning settled along the way stays only in that round's report, the next round runs into the same question from scratch.

→ The coupon went to 45 people and not 120. By the next quarter, 30 of the 75 paused customers hadn't come back in more than three months. So they decided to give "long-paused customers" a name of their own, and added a line to the changes. When to open an agreement again is in 7.6.

Once something settled this way starts being used beyond this one result, in other work, it needs a way of being looked after. That is appendix D.

---

## C.5 The whole map: six layers

If you've tried it on one result and found it worth using, this map helps when you look at the whole organization. You don't have to fill it in from the start.

| Layer | What it asks | Who leads | Where it connects |
| --- | --- | --- | --- |
| Mission | Why do we exist? | People | |
| Core values | What do we put first? | People | Chapter 3. What matters more |
| Vision | What state are we trying to bring about? | People | |
| Goals | What do we have to achieve for that? | People and AI | Chapter 2. What you want |
| Thinking sequences | How will we think our way to that goal? | People and AI | C.2 |
| Action items | What do we do right now? | Mostly AI, with people adding judgment | Chapters 4 and 5 |

This table is the four questions from the main chapters, stretched to the size of an organization. What was "what matters more?" in one person's instructions becomes core values in an organization, and "what do you want?" becomes goals. People lead the top three because those are standards the model can't set for you.

**Shared words aren't a seventh layer.** All six layers are written in words, so shared words don't sit in any one row. They lie underneath. A core value like "we respect the customer's choice" and a goal like "we lose fewer customers" only have force once it's settled what "customer" and "lose" refer to. If you've all agreed to go in one direction and keep drifting apart, check first whether it's the purposes that differ, or what the words mean.

---

## C.6 What moves and what stays

In the table in C.5, the border between "people" and "AI" moves. As models get better at planning, AI will be the one to draft the order you think in. The same goes for finding words that have split, and for drafting word agreements. The number of layers and the shape of the table may change as well.

Even so, two things stay.

- **Who approves.** Which meaning to count by, what to put first, whether to accept the result: people decide these. As chapter 4 said, where that line goes is fixed by where the responsibility sits, not by what the model can do.
- **The record of your judgments is an asset.** How an organization judged stays useful longer than what it carried out. An organization that can answer "why did we take out paused customers again?" can start its next judgment from there.

---

## C.7 A record of one trial

On December 23, 2026, C.4 was applied in the workspace where this book is made. This isn't a made-up story. It's an actual record. Let me say first that it covers one and a half cases, and that steps 5 and 7 couldn't be run.

### What it was tried on

This workspace belongs to one person, and the work is shared out among several AI sessions. Each session reads different instructions. The result chosen was **a list of candidate rules**. From the retrospective written each time a piece of work ends, it collects "behavior to keep to from now on", counts how many times each has been seen, and decides whether to make it a rule. The session that writes the retrospective, the one that collects, and the one that sorts them out and asks the person all read different instructions.

| Step | Done? | What was seen |
| --- | --- | --- |
| 1. Pick a result | Done | Three results met both criteria. Of those, the one chosen was "the one where the record itself says that the mismatch came from words", and that criterion wasn't in the book |
| 2. Write the order | Done | Writing the table brought two blanks to light. There was no place where anyone looked at whether an adopted rule had been right, and at one step the one who judged was different every round |
| 3. Find split words | Done | Six sets of instructions gave 15 to 21 words. Ten words had actually split, according to the records, and all ten were found from the instructions alone |
| 4. Filter and write agreements | About half | Looking only at the "what gets handed over" column would have missed three of those ten. After filtering, roughly eleven were still left. Which meaning to go with is for the person, so that wasn't settled |
| 5. Settle the arguments left | Not done | This is the person's decision. There was a record of it having been settled once before |
| 6. Put it on one page | About half | A document that did the job of the one page already existed, and even so things slipped past it in two places |
| 7. Run it and open it again | Not done | This needs a real round. It went only as far as holding two of the questions up against the records of the last five rounds |

### Where it matched chapter 7

- **One word was settling a number.** There were 14 proposals to turn behavior seen only once into a rule, and 12 of them had come up because of a single mark, "caught outside the harness". The harness here means the automatic devices that check the work. When the candidates were first collected, what an automatic check had caught was read as outside the harness. Later, when the threshold was being reset, it was seen as inside. It has the same shape as the 120 in chapter 7.
- **One side counted the same thing as four, the other as two.** One counted how many times it had happened, and the other counted how many retrospectives mentioned it. The threshold was that anything seen twice or more becomes a rule without asking the person, so near that edge this difference changes the decision.
- **A copy had drifted.** The instructions for the session that collects pointed to the rule document and also repeated a few of its lines, and one of those lines was different from the original. It's a real-life example of why "write it in one place only", from 7.6, is needed.

### What was corrected because of it

| What was corrected | Why |
| --- | --- |
| The test in C.0 for skipping this appendix | There was only one person, but three places that receive instructions, and everything this appendix deals with happened just the same |
| The "who judges" column in C.2 | Of the five rows, a person did the judging only in half of one row and part of another. Even so, "divide where the one who holds the standards changes" worked as it was |
| The instructions in step 3 | Unless you ask for the place of each use, a person has to find all twenty in the originals. When results and records were given along with the instructions, 10 of 17 came with a number that had really come out different |
| The order of filtering in step 4 | The three that the "what gets handed over" column missed were words that say who judges and when it starts. The criterion that worked best in practice was "words that have thrown something off lately" |
| "What would tell us this is wrong", in step 5 and on the page | The decision records here had this field. But step 2 brought to light that there was no place where anyone looked at it |
| The third question in step 7 | The meaning of a split word had been settled on the spot during a run, and it had stayed in that round's report without going back into the rule document |
| "Some words don't settle even with a meaning written down", in 7.4 | "The same behavior" had to be judged every time even with a meaning written down. The answer found here wasn't a definition but a default |

Some things were left out, too. There were a few cases where the same seat went by several names (different words, same meaning), but no record was found of a number or a decision changing because of it. By the test in 7.3, they were left alone.

### How far can you trust this record?

- **It's one and a half cases.** One result where five steps were done, and one that went only as far as step 4.
- **The result chosen was the one most like the example in the book.** It's a list that gets made again and again, and its numbers decide what happens next. With the second result, which was less alike (the path a piece of work takes from being registered to being archived), the criteria in step 4 filtered out only about half, and a large share of what was found wasn't about the meanings of words but about copies gone stale.
- **Steps 5 and 7 couldn't be run.** Whether the seven steps connect all the way through isn't known yet.
- **It isn't an organization with several people.** It's one person and several AI sessions. Things like power between teams, or meetings, weren't there.
- **Both the side that searched and the side that compared are AI models of the same family.** Asking two people separately (number 2 under "Try it" below) wasn't possible.

I'll note the effort as well. Running step 3 once took about 6 minutes, and comparing the twenty it gave with the originals took longer than that. Keep that in mind when you weigh the case against, below.

---

## The case against: the framework is too big

This is the strongest objection to this appendix. If you work alone or in a small team, you may find that while you were making a table of steps and word agreements, not one piece of the real work moved forward. When this book was being written, too, the work got split into five levels, and we broke rules we had set for ourselves (appendix B.5).

Agreeing on words can make this problem **even bigger**. Meetings about meanings never end, and when you write one definition, you want to define the words inside it as well. That's why this appendix doesn't add another layer, and why it ties the words to agree on to those that appear in the "what gets handed over" column. If it's still too big, use just these three, each with one line for the reason.

1. **One word that has split.** The meaning and the "not this" line of one word that has lately thrown off a number or a decision.
2. **One line with the order of your values.** What do we put ahead of what?
3. **One person who approves.** When several sets of instructions meet in the same result, whose standard is final (3.3)?

If writing and keeping the agreements takes more effort than redoing things when they went wrong, the right thing is to stop.

---

## In short

- Write down the order you think in with three columns: **the question, who judges, what gets handed over to the next**.
- Look for words to agree on first among **the words that have thrown something off lately**, and then in **the "what gets handed over to the next" column**. Agree on the words before you run it, but don't try to agree on all of them before you start.
- When things collide, check **first whether the words mean different things**, and settle the arguments that are left by the order of your values.
- Finding the words that have split is for AI. **Which meaning to go with, and approving, is for people.**
- If you settle a meaning along the way, **write it back onto the page.** Leave it only in that round's report, and you'll be asking again next time.
- Don't use the whole framework. Start with **one word that has split, one line with the order of your values, and one person who approves**.

---

## Try it

Pick one result your team shares, and do just the first three steps of C.4.

1. Write down the questions that lead to that result, five at most, and next to each the name of the person who judges. If there's a row where no name comes to mind right away, decide that before any words.
2. Pick one word from the "what gets handed over to the next" column and ask two colleagues separately: "What does this word include, and what doesn't it?" If you work alone, give the instructions for the step that hands the word over and for the step that receives it to a new conversation each, and ask the same question.
3. If the answers are the same, you can stop there. If they split, go on to step 4.

---

## Sources

The materials on the meanings of words are at the end of chapter 7. "Humans steer. Agents execute." comes from the article below, checked on December 22, 2026.

- OpenAI, Harness engineering (February 2026): https://openai.com/index/harness-engineering/

What C.7 describes comes from the records below, in this book's own repository (the workspace where this book is made). They were checked on December 23, 2026, and are in Korean.

- Decision record DE-00000104 (the threshold for candidate rules): https://github.com/noory-code/noory-ai/blob/acdc6967d167acc0dcb278c70f08356489d5e0e5/.stage/decisions/pending/DE-00000104.md
- Work retrospective R-00000415: https://github.com/noory-code/noory-ai/blob/main/.stage/official/work/archive/retrospectives/R-00000415.md
- Work retrospective R-00000423: https://github.com/noory-code/noory-ai/blob/main/.stage/official/work/archive/retrospectives/R-00000423.md
- Work retrospective R-00000452: https://github.com/noory-code/noory-ai/blob/main/.stage/official/work/archive/retrospectives/R-00000452.md
- Work retrospective R-00000476: https://github.com/noory-code/noory-ai/blob/main/.stage/official/work/archive/retrospectives/R-00000476.md
- The rule document, and the instructions that copied from it: https://github.com/noory-code/noory-ai/blob/acdc6967d167acc0dcb278c70f08356489d5e0e5/stage/skills/stage-retrospective/rule-promotion.md , https://github.com/noory-code/noory-ai/blob/acdc6967d167acc0dcb278c70f08356489d5e0e5/stage/scripts/subsession_brief.py

---

**Previous**: [Appendix B. How to do it in 2026, as a developer](appendix-b-developers-2026.md) | **Next**: [Appendix D. Looking after an organization's context](appendix-d-organization-context.md)
