<!-- English draft. Made from ../v2/09-shared-context.md at commit a5623619. Words and voice: terms-and-voice.md -->
# Chapter 9. Context shared across jobs

### In this chapter
- When different kinds of work lean on the same decision, what to keep together and what to keep apart
- How to lay out one decision differently for each job, and how to send back the gaps that come to light
- What an organization should settle before it picks a place to store things: the owner, when to throw it away, who will see the result
- What can get worse the more you share

---

## To begin: which one is it?

The day after the Lunar New Year announcement from chapter 8 went out, the side-dish company got a question. This is a made-up story as well.

> **Customer**: The announcement says free delivery at $30 and up, but I have $32 worth in my cart and I'm being charged for delivery.
>
> **Customer support's AI**: We're sorry for the trouble. Delivery on this Lunar New Year box is free for every customer!
>
> **Customer**: Then why does the checkout say this? Which one is it?

About the same delivery charge, three jobs were saying three different things.

| Job | What it said | Why |
| --- | --- | --- |
| The announcement (marketing) | Free at $30 and up | It had seen the final decision |
| The reply (customer support) | Free for every customer | It still had the draft it was given in week one |
| The order screen (development) | Delivery charged | The customer had used a 10% coupon, which brought it to $28.80. It went by the amount after the discount |

Writing, answering customers, coding. The work is different and so are the tools, but all three were leaning on one and the same decision. The reply had looked at **an outdated decision**, and the order screen had filled **a blank nobody had settled** all by itself. Whether it was before or after the discount was something no one had ever decided.

Chapter 8 was about carrying one job forward over time. This chapter is about carrying things **between different jobs**. It happens even when you work alone. If you're the one who writes the product page, answers the questions and does the bookkeeping, your three conversations are the three teams.

---

## 9.1 Keep together only what has to change together

The first solution that comes to mind is to put everything in one place: one folder with every document in it, connected to every AI. But collecting things and looking after them are two different jobs. Models will get better and better at filtering out what isn't relevant, but someone still has to write down what has changed. The more you collect, the more documents there are that have changed without anyone writing it down, and as we saw in chapter 8, a model can tell you that old content with confidence.

Use this question to decide what to keep together.

> **If this changes, do both jobs have to change?**

| What | Jobs that have to change with it | Where to keep it |
| --- | --- | --- |
| The terms for free delivery | Announcement, replies, order screen, bookkeeping | Together |
| Why we sell this box (to give new customers a taste) | Announcement, what goes in the box, replies | Together |
| Words whose meanings split (chapter 7) | Every job the word crosses over to | Together |
| The tone of the announcement | Announcement | Inside marketing |
| Finance's cost sheet | Bookkeeping | Inside finance. Only the conclusion goes out |

What belongs together is usually **the purpose, the decisions, the meanings of words, and the lines that must not be crossed**. The way there, the drafts and the preferences can stay where they are. Don't tie things together because they look alike. If you tie together things that are free to change separately, then every time one side changes something for its own reasons, the other side gets shaken.

And when you do keep something together, put it in **the narrowest place that covers every job that needs it**. If three jobs use a decision, a place those three can see is enough. A place the whole company sees is for things that would make every job in the company change with them.

---

## 9.2 Keep one decision, and lay it out differently for each job

### Don't copy it. Point to it

Customer support's AI got it wrong because it was holding **a copy** of the decision. A copy doesn't change when the original does. In chapter 7 I said to write the meaning of a word in one place only. For the same reason, write a decision in one place only, and in the instructions just point to it.

> For delivery charges, please follow the document "Decided for the Lunar New Year box". If you couldn't open the document, or it doesn't cover the case, don't guess. Pass it to the person in charge.

Even so, there are places where you can't help copying. A printed flyer, an email already sent, a number built into a program. The same goes for apps and programs that can't open the document. Write those down next to the decision under **"Used in"**. On the day the decision changes, that list is your list of places to correct.

### The same decision, different uses

Keeping one decision doesn't mean showing it to everyone in the same way. Different kinds of work need different things from it.

| Job | What it needs from "free delivery at $30 and up" |
| --- | --- |
| Announcement | One line with the terms, and from when until when |
| Replies to customers | The terms, a reason that can be told to customers, someone to pass exceptions to |
| Order screen | The exact edge. Before or after the discount? Does money paid with reward points count? |
| Bookkeeping | Who bears the delivery cost, and why it's $30 |

So don't go to the trouble of making a separate summary for each job and handing them out. Those summaries are the next outdated drafts. **Keep the decision in one place, and let the purpose of each job settle what it draws from it.** Picking out the right part is something models keep getting better at.

---

## 9.3 Send the gaps back

There's something interesting in that table. As long as you were only writing the announcement, "free at $30 and up" was enough. That nobody had settled whether it was before or after the discount came to light **only when someone built the order screen**.

Different kinds of work poke at the same decision in different places. Code can't get past a blank that writing can slide over, and customers ask the "why?" that code never asks. So another job isn't a nuisance. It's **a pair of eyes that finds the gaps in your decisions**.

The trouble starts when whoever finds the gap fills it alone, on the spot. The order screen's AI settled on the amount after the discount and told no one. It's the fork that goes by unnoticed, from chapter 3, only this time it was between one job and another.

> If you find a gap or a contradiction in a decision we share, don't settle it alone. Write down what is missing, what the options are, and whose work each one would change, and send it back.

Sometimes it can't wait. Then settle it provisionally, on the side that is easier to undo, and send it back **marked "provisional"** (4.3).

So shared context needs two roads. Decisions travel the road down, and gaps travel the road up. Only the owner of a decision corrects it.

```mermaid
flowchart TD
    D[Shared decision: the owner corrects it]
    D -->|Draw what is needed| A[Announcement]
    D -->|Draw what is needed| B[Replies to customers]
    D -->|Draw what is needed| C[Order screen]
    A -.->|Send gaps back| D
    B -.->|Send gaps back| D
    C -.->|Send gaps back| D
```

At the side-dish company, the CEO settled it, "$30 or more, before the discount", and the person in charge of marketing, who owns this decision, corrected that one entry. The announcement, the replies, the order screen and the bookkeeping now all gave the same answer. The gap came to light on the order screen, but everyone was better off for it.

---

## 9.4 The owner comes before the storage

When there are dozens or hundreds of decisions like this, it becomes a matter for the organization. Then people usually go looking for a tool first. Which wiki to use, which AI search to plug in. But what a tool solves is **finding what is written down**. If a decision changed and nobody wrote it down, no search will turn it up, however good it is. Put good search on top of storage nobody looks after, and all you get is outdated answers, faster.

Before you choose where to store things, settle three points for each decision.

### Who corrects it?

An entry without an owner is one nobody corrects and nobody can delete. It's the same as writing "Decided by" in chapter 7's word agreement. Write the owner down as **a role**, not as a person's name. People move on, roles stay. Leave reading and suggesting open to everyone, AI included. Only correcting is the owner's.

### When is it thrown away?

Organizations are diligent about piling things up and lazy about throwing them out. If you throw something out and it causes trouble, somebody is responsible. If it just sits there going stale, nobody is. So when you write something down, also write **the day it ends, or the sign to look at it again**, such as "when the Lunar New Year holiday is over". An entry past its date can be set to read "needs checking", even before anyone deletes it.

### Who sees the result?

With files, it was enough to settle "who can open this?" When an AI reads them, there is one more thing to ask. **Who sees the result the AI makes after reading this?**

In the record in chapter 8, the reason free delivery starts at $30 was written as "below that, every sale loses money". Keeping the reason was the right thing to do. But what if customer support's AI reads this and kindly explains it to a customer? **Sometimes a reason has to be visible to fewer people than the decision.** So for decisions that outward-facing work leans on, it's a good idea to write down separately "a reason we can give outside".

You also need to look again at the documents you already have. Companies have many documents whose permissions are wide open but that nobody looked at, because they were hard to find. Microsoft explains that Copilot, which finds company documents for you, follows the permissions that already exist. That's reassuring, but read it the other way around, and it means that where permissions are open by mistake, it will find things **exactly as open as they are**. In the same document Microsoft, too, sets aside a separate step for first cutting back what has been shared too widely by accident. Secrets that were safe because they were hard to find aren't safe anymore.

Settling these three points is, each time, a decision, and one that comes with responsibility. As we saw in chapter 6, block with a tool what can be blocked, but no tool will settle **who is responsible**.

---

## 9.5 When what comes from above collides with what is close by

An organization's context comes in layers. The whole company's, the team's, this job's. Where they overlap, they sometimes collide. The company says "every reply should be formal", and the customer support team says "keep it relaxed with regulars".

The model reads both and picks one. Don't leave it to pick. Settle the order.

> **Lines follow the wider layer. Ways of doing things follow the closer one.**

"Customer information doesn't leave the company" is a line. No team's circumstances should loosen it. It's fine for a team to draw it tighter. "Formal" is a way of doing things, and whoever is closest to the customer knows better. The two questions from chapter 4, can it be undone and does someone get hurt, tell lines from ways of doing things here too. What the company puts first (3.4) follows the wider layer as well, just as lines do. If two teams collide and each has its own order to fall back on, there's no way to resolve it.

And the less text that comes down from above, the better. A single sentence up there lands on the desk of every job. In company-wide instructions, keep only **the lines no team may cross, and the order in which the company puts things first**.

---

## Sorting principles from techniques

| Content | Kind | Where |
| --- | --- | --- |
| Keep together only what has to change together | Principle | Main chapters |
| Keep a decision in one place and point to it | Principle | Main chapters |
| Send gaps and contradictions back to the owner | Principle | Main chapters |
| For each decision, settle the owner, when to throw it away, and who will see the result | Principle | Main chapters |
| Lines follow the wider layer, ways of doing things follow the closer one | Principle | Main chapters |
| Picking out the part each job needs | Left to the model | No need to write it down |
| Limiting who can see something | Tool | Chapter 6, appendix B |
| Doing it once, from start to finish, in an organization | A method to follow | Appendix D |
| Giving the same instructions to several repositories and tools | Technique | Appendix B |

---

## The case against

### Share only what overlaps, and what doesn't overlap gets buried

This is the strongest objection to the chapter. In a 1985 experiment, students in groups of four had to choose one of three candidates. When everyone was given all the information, 83% of the groups chose the best candidate. When the same information was broken up, so that each person's piece alone made another candidate look better, that fell to 18%. The answer was there to see if they had put the pieces together. The discussion didn't correct the initial lean, and what only one person had known wasn't remembered any better after it. The researchers' reading was that people talk more about **what everyone already knows** than about what they alone know.

People who build AI say something similar. Cognition, which makes a coding agent, wrote in 2025 that you should, by default, stay away from setups that divide work among several AIs. And when you do share context, they said, **share the full trace of the work** and not just individual messages. Every action carries decisions that nobody wrote down, and when decisions that haven't seen each other collide, the result is bad. This isn't an experiment. It's the view of people who have built such things.

Both are right. So please read it like this. **If several are making one result together**, sharing even the way there is the right thing. When this chapter says "only what overlaps", it means jobs that make **different results** and share just a few decisions. And even then, make it visible where the unshared things are and who knows them. Not everyone has to know everything, but everyone has to know **who knows**.

### Share, and you're wrong together

Keep something in one place, and one wrong sentence makes every job wrong at once. If each had kept their own, someone would probably have been right. On the other hand, you only have to correct it once. Whether that is a good trade depends on **whether anyone notices it's wrong**. In an organization where the road back is blocked, it may be better not to gather things at all.

### The people who write it down aren't the ones who benefit

When an organization's records fail, the reason usually isn't technical. In 1988 Jonathan Grudin named, as one reason shared software fails, that **the people who benefit aren't the people who do the extra work**. Shared context is exactly like that. The one who writes it down is busy with their job, and the one whose life gets easier is somebody who comes along later.

Now that AI writes the drafts, there's less work in writing things down. But the work of checking whether they're right is the same as ever. So "let's all keep good records" won't solve it. Either make looking after them **count as part of somebody's job**, or, if you can't, share less.

### If everything is visible, nobody floats an idea

If AI reads every chat and every meeting and builds up the context by itself, will these problems be solved? It would certainly be convenient. But when a researcher hung curtains around a few production lines at a large phone factory in China, productivity on the lines hidden from the managers' view actually **rose, by as much as 10 to 15%**. With fewer eyes on them, the workers saved the effort they had been putting into hiding things, and felt free to try new ways of working.

Something like "free for everyone would be cleaner", which the marketing person floated in chapter 8, gets said when people believe it isn't being recorded. If every word becomes the organization's context, people will say only what has been decided. Then the thinking that leads up to a decision disappears. **The people who said it should have a say in what gets collected**, and what was only floated has to be allowed to vanish as just that.

---

## In short

- What to keep together is **what would make both jobs change if it changed**. Usually that is the purpose, decisions, the meanings of words, and lines.
- Keep a decision **in one place and point to it.** Where you can't help copying, keep a list.
- Different kinds of work find **the gaps** in a decision. Have them **sent back to the owner**, not filled alone.
- Before storage, settle **who corrects it, when it's thrown away, and who sees the result**.
- When layers collide, **lines follow the wider one, ways of doing things follow the closer one**.
- Don't collect everything. Collect only as much as you can afford to look after, and only what the people who said it are fine with.

---

## Try it

Think of one thing you decided last month. A price, a schedule, a name, anything will do.

1. Write down every job that leans on that decision. If you have conversations only you use, count each one as a job. How many of them are holding a copy?
2. Of those jobs, take the two that are least alike, give each one's AI just the one-line decision, and ask: "To do this job, what else would have to be settled in this decision?" Whatever is new in the two answers is a gap you haven't settled yet.
3. Next to the decision, write the owner, when to look again, and a reason you can give outside. If the owner is blank, start there. How to go on in an organization is in appendix D.

---

## Sources

These are the materials this chapter leans on. On December 23, 2026, the full texts were opened and checked against the passages here. The papers by Wegner et al. and Bernstein couldn't be opened directly, so those were checked only by their summaries. The story of the side-dish company is made up. "Keep together only what has to change together" and "lines follow the wider layer, ways of doing things follow the closer one" are this book's suggestions. No study was found that measured their effect.

- Stasser, Titus, Pooling of Unshared Information in Group Decision Making (1985): https://www.uni-muenster.de/imperia/md/content/psyifp/aeechterhoff/vorlesungkommunikation/stasser_titus_unsharedinfogroupdisc_jpsp1985.pdf
- Cognition, Don't Build Multi-Agents (June 2025): https://cognition.com/blog/dont-build-multi-agents
- Wegner, Erber, Raymond, Transactive Memory in Close Relationships (1991; the idea of a shared memory of who knows what. It's a memory experiment with couples, and "everyone has to know who knows" is this book's suggestion): https://scholar.harvard.edu/sites/scholar.harvard.edu/files/dwegner/files/wegnererberraymond1991.pdf
- Grudin, Why CSCW Applications Fail (1988): https://www.cs.uml.edu/~holly/teaching/91550/spring2012/p85-grudin.pdf
- Bernstein, The Transparency Paradox (2012): https://dash.harvard.edu/bitstream/handle/1/33780569/bernstein_transparency-paradox.pdf?sequence=1
- Microsoft, Get ready for Microsoft Copilot and agents with SharePoint Advanced Management (updated November 20, 2026; on AI following existing permissions, preventing oversharing, and sites without owners): https://learn.microsoft.com/en-us/sharepoint/get-ready-copilot-sharepoint-advanced-management

---

**Previous**: [Chapter 8. Context, what is in front of the model](08-context-in-front.md) | **Appendix**: [Appendix A. How to do it in 2026, without code](appendix-a-non-developers-2026.md)
