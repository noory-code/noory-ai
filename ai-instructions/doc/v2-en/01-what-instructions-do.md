<!-- English draft. Made from ../v2/01-what-instructions-do.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Chapter 1. What instructions do

### In this chapter
- A way of seeing it: giving instructions isn't steering an AI, it's passing on the standards you judge by
- Five qualities of good instructions, and why you need them even as models improve
- How to sort a set of instructions, sentence by sentence, into decisions, techniques and information

---

## To begin: giving work to a capable new hire

Say someone really capable has just joined your team. They write well, they find things quickly, and they're good with spreadsheets. You ask them for a report. Do you need to say, "Keep your sentences short, check your spelling, and think it through step by step"?

No. They already do that well.

What you do need to tell them is something else.

- "The CFO is reading this at next week's leadership meeting."
- "This time, cutting costs matters more than revenue."
- "Leave out the name of the new product. It isn't final."
- "The numbers have to match last month's closing statement."

However capable the new hire is, they can't know these things on their own. They are your company's circumstances, your priorities, the lines nobody should cross, and the way you'll tell whether it went well. In other words, **your judgment**.

It's the same when you give instructions to AI. As models get better, there is less to say about *how*. What is left is *what*, *why* and *how far*. This book is about the part that is left.

---

## 1.1 Instructions pass on the standards you judge by

When we write instructions, we tend to describe how the AI should behave. We give it a role, set the steps, choose the tone. When models were clumsier than they are now, this worked quite well.

But look at it from another side, and what instructions really do is something different.

> **Instructions take the standards you judge by out of your head and pass them on, so they can be used when you aren't there.**

If you were sitting next to the AI, you could correct it every time it got confused. "No, not that way. This way." Instructions are for when you aren't in the room. When the job runs again next week. When a colleague runs it for you. When a scheduled task runs by itself before dawn. At those moments, all the AI has to lean on is the standards you wrote down.

So the question that separates good instructions from bad is not "how detailed are they?"

> **"When I'm not there, can the AI make the call I would have made?"**

To answer that, you need to know what your instructions can't do without, and what they can. That is what this whole book is about.

---

## 1.2 Five qualities of good instructions

Instructions that pass on your standards well have five qualities. You can use them again (reuse). People can tell what they'll get (consistency). They can be improved (improvement). They can be shared (collaboration). And they still work when the job gets bigger (extension).

Ask why we need these, and the easy answer is "because AI is imperfect". AI answers differently every time, so we need consistency. AI misses the background, so we need to write everything down. But that reason gets weaker as models get better, and when the reason weakens, the principle starts to wobble with it.

The real reason for all five lies with **people and organizations**, not with the AI.

| Quality | The reason that fades (AI and the chat window) | The reason that stays (people and organizations) |
| --- | --- | --- |
| Reuse | You have to write the prompt again every time | People forget, and making the same judgment over and over is a waste |
| Consistency | AI gives different answers to the same question | Whoever receives the result needs to know what is coming |
| Improvement | There is no history of changes to a prompt | An organization can only learn if it remembers why it changed a standard |
| Collaboration | Chat logs are hard to share | A team should be able to use what one person has been carrying in their head |
| Extension | Every new situation needs a new prompt | The same standards should hold when the work gets wider |

There's no need to memorize the five. Here is just a quick look at each.

- **Reuse**: last week you decided, "Let's put costs first." Forget that, and this week you'll think it all through again. You keep instructions **so that you don't forget your own judgment**, not for the AI's sake.
- **Consistency**: all you said was "write me a report", and you got five pages on Monday and two on Friday. That is less a flaw in the AI than **a sign that a standard is missing**. Your manager would have been just as puzzled had a person written them.
- **Collaboration**: if you have to explain out loud every time a colleague asks "how did you get this?", the standard is still **in one person's head**.
- **Extension**: don't fix "Seoul" in the text. Leave a blank, "[region]", and fill it in each time. Then the same standards work for Busan, and for the whole country.
- **Improvement**: when you change your instructions, keep **the reason for the change** more than the change itself. One line is enough, as below. Then you have an answer three months later when somebody asks, "Why do we have this limit?" And when things change, you can tell which rules are safe to drop.

```
v2.0: added a column for percentage change (the CFO looks at month over month first)
v2.1: 200-word limit (material for the leadership meeting has to fit on one screen)
```

---

💡 **The five qualities in one line**

> Good instructions carry **the standards you judge by** across time (reuse, improvement), to other people (collaboration) and into wider work (extension), in a way others can count on (consistency).

None of the five depends on how smart the model is. That is what makes them principles.

---

## 1.3 Sorting sentence by sentence

Now let's look inside a real set of instructions. Here is one for summarizing meeting notes, of a kind many people use.

```markdown
You are a professional secretary with ten years of experience.
Read the meeting notes below carefully, step by step, and summarize them.
Give the decisions, who is responsible and the deadlines in no more than five lines. My manager will read this on a phone between meetings.
If it won't all fit in five lines, keep the decisions before the discussion.
Leave out any personnel matters that haven't been announced.
Every action item needs a person and a deadline. If the notes don't give one, don't leave it blank. Write "not set".
```

Put the preface's question to each sentence. **"If the model were twice as smart and could look up everything I have, would it still need this sentence?"**

| Sentence | Would it still need this? | Kind |
| --- | --- | --- |
| You are a professional secretary with ten years of experience | No. Without it the tone may shift a little, but in many cases the summary is about as good | Technique |
| Read carefully, step by step | No. It does that anyway | Technique |
| Decisions, people, deadlines in five lines. Manager reads on a phone | Yes. Who gets this summary, and what goes in it, is for you to decide | Decision (what you want) |
| If it won't fit, decisions before discussion | Yes. What to save and what to let go is your priority | Decision (what matters more) |
| Leave out unannounced personnel matters | Yes. How much can be shared is a line you draw | Decision (what must not happen) |
| Every item needs a person and a deadline, "not set" if there isn't one | Yes. What has to be there for it to pass is for you to decide | Decision (how to check) |

Notice something odd? The two lines at the top look like the most important ones, and they are the first to go stale. The four after them look ordinary, and they stay the same when the model changes.

The third line also has a piece of information mixed in. That your manager reads on a phone between meetings is something a model might work out for itself, if it could read your mail and calendar. Even so, it's better to keep this one. It is the **reason** you settled on five lines. The information you can delete is the kind that isn't a reason for any decision. And that this summary is for your manager, and that it should hold the decisions, the people and the deadlines, won't turn up in any amount of reading. That is your decision.

And the four lines that stay match four questions, one each.

1. What do you **want**? (chapter 2)
2. What **matters more**? (chapter 3)
3. What **must not happen**? (chapter 4)
4. How do you **check** that it went well? (chapter 5)

Decision, technique and information sort sentences by **why they are needed**. The three boxes in the preface sort them by **where to put them**. Chapter 6 shows how the two connect. For now, it's enough if you can pick out the decisions.

### "Technique" doesn't mean "throw it away"

I don't want to be misread here. Calling a sentence a technique doesn't mean it's useless. With the model or tool you have now, it may still help. Just keep two things in mind.

- Techniques **expire**. That is why this book gathers them in the appendixes and puts a date on them.
- Techniques **can't stand in for decisions**. Writing "a secretary with ten years of experience" doesn't tell the model that your manager reads on a phone.

### The case against this distinction

In fairness, here is the other side.

First, **the border between information and decision moves.** A model that has read everything you've ever written might be able to guess your decisions too. "They have always put costs first, so they probably will this time." Even so, whether that guess is right, and whether you want to do the same again this time, is still yours to say. Only the way you pass on the standard changes, from writing it down to confirming it.

Second, **the label "principle" belongs to its time as well.** Many of the things I called principles in the first manuscript were really techniques for covering the weak spots of the models we had then. So this book tries not to present a list of principles as the right answer. It tries to hand you a question you can sort with yourself.

---

## In short

- Giving instructions isn't steering an AI. It is **passing on the standards you judge by, so they reach places where you aren't**.
- The five qualities of good instructions (reuse, consistency, improvement, collaboration, extension) still hold. But the reason for them is **what people and organizations need**, not what AI is bad at.
- You can sort the sentences in your instructions with one question: "If the model were twice as smart and could look up everything I have, would it still need this sentence?" The ones it still needs carry **decisions of yours**, not techniques and not information.
- The sentences that stay to the end answer four questions: **what you want, what matters more, what must not happen, how to check.**

---

## Try it

Take out one set of instructions, or one prompt, that you use a lot.

1. Ask of each sentence, "If the model were twice as smart and could look up everything I have, would it still need this?" Sort the sentences into decisions, techniques and information.
2. Match each decision to one of the four questions: what you want, what matters more, what must not happen, how to check.
3. Is there a question with no sentence next to it? That is the standard your instructions are missing.

---

**Previous**: [Preface](00-preface.md) | **Next**: [Chapter 2. What you want](02-what-you-want.md)
