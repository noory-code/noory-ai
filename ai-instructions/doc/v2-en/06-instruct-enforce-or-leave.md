<!-- English draft. Made from ../v2/06-instruct-enforce-or-leave.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Chapter 6. Instruct, enforce, or leave it?

### In this chapter
- Applying the claim from the preface to a real set of instructions
- The questions that decide which of three boxes a sentence goes in
- The habit of weighing what each line does against what it costs
- How to draw the boundaries again when they move

---

## To begin: the reason, not the fix

The first manuscript, the one I mentioned in the preface, had this sentence in it.

> If you understand why these individual fixes work, and what they rest on, you will be able to design your own when you meet a new constraint.

What this book is trying to say was already there. But at the time I took "constraint" to mean only the weaknesses of the model. It lost the middle of a long text, it made up facts, and it gave a different answer each time you asked. Over a year or so those weaknesses shrank quite a bit, and the fixes meant to cover them went stale along with them.

This chapter applies the same thought from another direction. It doesn't ask about the model's weaknesses. It asks **where each sentence belongs**. The preface introduced three boxes.

- **Keep in the instructions**: the standards that are yours to set
- **Enforce with a tool**: rules that must hold and that a machine can block or check
- **Leave to the model**: what the model already does well

Chapters 2 to 5 were about what goes into the first box. This one is about drawing the boundaries between the three.

---

## 6.1 Where does this sentence go?

Take one sentence from your instructions and ask two questions, in order. Whatever is left after both is what belongs in the instructions. The exception is **the real lines** you picked out in chapter 4. They skip the first question and go straight to the second.

```mermaid
flowchart TD
    A[A sentence in your instructions] --> Q0{Is it a real line that must not be crossed?}
    Q0 -->|Yes| Q2
    Q0 -->|No| Q1{Would the model do this without the sentence?}
    Q1 -->|Yes| M[Leave it to the model: delete it]
    Q1 -->|No| Q2{Can a tool block it or check it?}
    Q2 -->|Yes| T[Enforce it with a tool]
    Q2 -->|No| J[Keep it in the instructions]
    T --> R[Keep the reason and the standard to check against in the instructions]
```

### First question: would it do this anyway?

The first thing to ask is **whether the sentence is doing any work**. "Think step by step." "Answer like an expert." "Use correct grammar." Take sentences like these out, and today's models mostly do it anyway. In that case the sentence goes in the box you leave to the model. In other words, **you can delete it**.

How do you know? Don't guess. Check. Take the sentence out and run the cases you collected in chapter 5 again. Answers vary a little even for the same instructions, so run each case two or three times. If you still can't see a difference, delete it.

This is why the real lines are kept out of this question. Take out "don't delete customer data", and five runs will probably go fine. But a model crosses the line on rare occasions (4.4), and something rare doesn't show up in a handful of runs. That the line held five times doesn't mean it will hold the sixth.

### Second question: can a tool block it or check it?

If the sentence can't simply go, the next question is **whether there is some way other than asking**. A tool can do two things for you.

- **Block**: make it impossible in the first place. Don't give permission to delete, or put an approval step before sending (chapter 4).
- **Check**: have a machine inspect the result, as with word counts and formats (chapter 5).

If either one works, the sentence is a candidate for moving to a tool. Especially if breaking the rule **can't be undone**, asking isn't enough. Look for a tool first.

If you can't block it, **at least make it possible to undo**. Keeping a separate copy of the original, or turning on version history for a document, is also a tool at work. The more you can undo, the more you can leave to the model.

Some lines can't be blocked by a tool. "Don't promise refunds" is one, because it's crossed with words. Keep a line like that in the instructions, and as we saw in chapter 4, write down what to do instead and where to stop and ask.

### What's left is the instructions

What gets past both questions, **a sentence that changes the result when you take it out, and that no tool can block or check,** belongs in the instructions. Most of the answers to the four questions in chapters 2 to 5 end up here. What you want, what matters more, where the line is, and what you'd have to see to say it went well.

Information the model can't look up yet stays here too, since the result changes without it. But it's a sentence to delete on the day the model can see that material.

In chapter 1 we sorted sentences into decisions, techniques and information. There we were asking **why a sentence is needed**. Here we're asking **where to put it**. There is another difference. The preface's question is about the models to come, and the first question here is about the model you use now. So a technique that will be unnecessary someday still stays here if it helps today. The two connect like this.

| How we sorted it in chapter 1 | The box it usually goes in |
| --- | --- |
| Decision | Keep it in the instructions. If you use it again and again and have written it in a document, point to the document (chapters 8 and 9). A tool takes the part a machine can block or check |
| Information | If the model can look it up, delete it. While it can't, or if it is the reason for a decision, keep it in the instructions |
| Technique | If the result stays the same without it, delete it. If it still helps, keep it, and try taking it out again when the model changes |

### What stays even after a rule moves to a tool

The last step in the diagram is important. When you move a rule to a tool, don't wipe it out of the instructions completely. Two things should stay.

**One is the standard to check against.** A tool can do the counting, but the model has to know "under 100 words" to be able to write to it. Delete the standard and keep only the check, and the model gets its work thrown back again and again without knowing why. What you move to the tool is **the checking**, not the standard.

**The other is the reason.** Leave one line saying why the rule exists.

Once a rule is built into a tool, people easily forget why it's there. The tool blocks it, so there's no need to think about it. Then something similar comes along that the tool doesn't block, and nobody notices that it's the same problem. You can enforce behavior. You can't enforce good judgment.

> This folder is set to read-only. It holds the original customer data, and if that gets changed by accident there is no way to recover it.

This note doesn't do the tool's job. It only says **why** the tool does it. And a model that knows the reason will also be careful when it finds the same kind of file in a different folder.

---

## 6.2 What "a tool" means if you don't write code

"Enforce it with a tool" sounds familiar to a developer. Tests, permissions, automatic checks, a confirmation step before something runs: they already have these within reach. Appendix B lists the tools there are.

If you don't write code, this box may look empty. But you have more tools than you think. You just haven't been calling them tools.

| What you want to protect | A tool that needs no code |
| --- | --- |
| This file must not change | Share it as "view only" and keep the original somewhere else |
| Nothing goes out without approval | Set things up so the AI can only save an email as a draft, not send it |
| The format has to be the same every time | A document form, input rules in a spreadsheet, a fixed template file |
| The numbers must not be wrong | Recalculate the totals with a spreadsheet formula and compare with the original |
| Only certain material may be used | Upload only that material to the AI, or connect only that folder |
| Everyone has to give the same number for the same word (chapter 7) | Count it once, in one sheet, and have everyone take it from that cell |

The idea is the same. **Don't ask. Make it so that it can't be done any other way.** One permission on a share button is often surer than ten lines of instructions.

This box has its limits, of course. Tools enforce **only what can be enforced**. They can stop a file from being deleted. They can't stop a judgment from being wrong. So however wide the tool box gets, the instructions box doesn't disappear.

---

## 6.3 Weigh what a line does against what it costs

The first manuscript of this book told people to write "long and specific" instructions. The advice now tends to be the opposite: "keep it short". Research and experience have piled up showing that models miss important lines in long instructions.

This book takes neither as a principle. "Long" and "short" are both techniques, fitted to the limits of the models of their day. Once models follow long instructions well, the case for "short" goes away, and we end up repeating the same mistake in the other direction.

The principle that stays is this.

> **For every line, weigh what it does against what it costs.**

What a line **does** is how much the result changes when you take it out. The first question in 6.1 was a way of measuring exactly that.

What a line **costs** is more than you might expect.

- **It divides attention.** The longer the instructions, the less attention each line gets, from models and from people. The material and the earlier conversation that get read along with them draw on the same attention (chapter 8).
- **It divides weight.** As we saw in chapter 4, the more prohibitions there are, the lighter each one becomes.
- **It adds to what has to be maintained.** Someday, for every line, somebody will have to judge: "can I delete this?" A line without a reason makes that judgment impossible.

A line you worked hard on doesn't necessarily do anything. A 2026 study tested the instruction files people give to AI coding tools. Even files written by hand didn't clearly raise the success rate, and they did raise the cost (appendix B.10). There is no evidence yet that instructions written the way this book suggests are an exception. So don't take the book's word for it. Measure.

If a line does more than it costs, keep it. If not, delete it. This weighing can come out differently every time the model changes. So it isn't something you settle once. It has to be **a habit**.

---

## 6.4 The boundaries move

The boundaries drawn in this chapter aren't fixed. If anything, they move every year.

- When models get smarter, **the box you leave to the model** gets wider. Sentences you once had to write are no longer needed.
- When tools get better, **the box you enforce** gets wider. A rule you could only ask for before can now be blocked with one setting.
- When models can read your company's documents and past conversations directly, they'll also find the **information** you used to write in the instructions box. But if a word means different things in different documents, a model can find that out and still not settle which one to use (chapter 7). And if a decision has changed and the change isn't written anywhere, it will just follow the old one (chapter 8).

That is why the main chapters don't say **where the boundaries are right now**. Their current position is in appendixes A and B, with a date. The main chapters only keep **the way to draw them**. When the boundaries move, only the appendixes need rewriting.

### What stays to the end

If the boundaries keep moving, what will be left in the instructions box at the end? This is just what the question in the preface was asking: which sentences a model would still need, even if it were twice as smart and could look up everything you have. Probably ones like these.

- **What** are you trying to do with this work?
- When good things collide, **which do you put first**?
- **What** do you make a line that must not be crossed, and who answers for it?
- **What** would you have to see to say it went well?

Yes, the four questions from chapters 2 to 5. However much a model learns to find and read on its own, the answers to these have to come from you. They aren't information. They are **decisions**.

---

## Putting it on one page

In chapter 1 we took apart the instructions for summarizing meeting notes, sentence by sentence. This time let's sort a slightly longer set into the three boxes. These are instructions for drafting replies to customer questions.

| Original sentence | Box | Reason |
| --- | --- | --- |
| You are a customer service expert with ten years of experience | Model (deleted) | The tone is nearly the same without it |
| Think step by step before you answer | Model (deleted) | Today's models do this by themselves |
| Put what the customer should do next in the first sentence | Instructions (chapter 2) | What we want the customer to do after reading our reply is ours to decide |
| Being accurate comes before being friendly. If you don't know, say so | Instructions (chapter 3) | It gives the order at a fork |
| Don't promise refunds. If one looks necessary, pass it to the person in charge | Instructions (chapter 4) | A line whose crossing can't be undone, with what to do instead |
| Don't send anything yourself | Tool | Set it up so that it can only save drafts. One line in the instructions gives the reason |
| Under 100 words | Instructions (chapter 2) + tool | The model has to know the standard to meet it, so it stays. Only the counting goes to a tool |
| At the end, add the titles of the help articles you relied on | Instructions (chapter 5) | It leaves something to check in the result |

Of eight lines, two were deleted, one moved to a tool, and five stayed in the instructions. For one of those five, "under 100 words", a tool took over just the counting. Each of the five answers one of the four questions. The instructions did get shorter, but that wasn't the goal. The goal was **for every sentence left to be doing some work**.

---

## The case against: this whole distinction may be a technique of 2026

Let me also write down an objection to the entire book. **The idea that you "instruct only what the model can't set for you, and enforce the rest with tools" may itself be a technique of its time.**

The first manuscript presented "long and specific" as if it were a principle. This book may be doing the same, taking a solution fitted to today's models and tools and calling it a principle. Read it again in a few years, and the three boxes themselves may be the first thing to look dated.

There is no way to escape this objection completely. As I said in the preface, sorting techniques from principles is itself a hypothesis. But there are two things the book can do.

- **Not rest the distinction on the model's weaknesses.** The ground here is "write it down because it's yours to decide", not "write it down because the model can't do it". However good models get, they can't make your decision for you. That premise leans on where the responsibility sits, not on how able the model is.
- **Leave behind a way to draw the boundaries again.** Even if the three boxes shift, the habit of weighing each line and keeping its reason can be used as it is to draw the next set of boundaries.

And if it's still wrong, the next edition can fix it. That is how this one came about.

---

## In short

- Ask two questions of every sentence. **Would the model do this anyway? Can a tool block it or check it?** What is left after both is your instructions. Don't use the first question to delete a real line. Take it straight to the second.
- Even when a rule moves to a tool, keep **the reason and the standard to check against** in the instructions. The tool can count, but the model has to know how many words it gets.
- You have tools even if you don't write code. **View-only sharing, saving as a draft, forms, formulas.**
- Neither "long" nor "short" is a principle. **Weigh what each line does against what it costs.**
- The boundaries move every year. The main chapters cover **how to draw them**, the appendixes **where they are now**.
- What stays to the end is the four questions. The answers to them aren't information. They are **decisions**.

---

## Try it

This is the last exercise on polishing a single set of instructions. Take out the one you use most right now.

1. Pick out the real lines first and set them aside. Ask the two questions from 6.1 of the rest, and put each sentence in one of the three boxes.
2. Delete the sentences in the "model" box one at a time, and compare the results each time, using the cases you collected in chapter 5. If nothing changed, leave them deleted.
3. Pick one sentence in the "tool" box, and look for a way to block it with an app or a setting you already use. If you can block it completely, replace the sentence with one line giving the reason. If you can only check it, keep the standard where it is.
4. Mark which of the four questions each sentence in the "instructions" box answers. If one of the questions has nothing, that is the next sentence to write.

Then do this exercise again with the same instructions a year from now. How far things have moved between the boxes will show you how much models and tools changed in that year.

---

**Previous**: [Chapter 5. How to check](05-how-to-check.md) | **Next**: Chapter 7. Same word, same meaning (not in English yet. [Read it in Korean](../v2/07-same-word-same-meaning.md))
