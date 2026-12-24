<!-- English draft. Made from ../v2/02-what-you-want.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Chapter 2. What you want

### In this chapter
- The first question your instructions have to answer: what do you want?
- A good order for settling purpose, output and input
- When you can't yet see clearly what you want, how to find it together with the AI

---

## To begin: what's missing from "summarize this"

"Summarize these meeting notes."

Give today's models that one line and you get a perfectly decent summary. The sentences flow, and it catches most of what matters. And yet sometimes you look at it and, strangely, there's nothing you can do with it. Why?

The summary is fine. Nobody had decided **what it was for**. Were you going to put a decision in front of your manager? Bring a colleague who missed the meeting up to date? Keep a record you could search later? A good summary for one of these is a completely different thing from a good summary for another.

The model knows how to summarize. What it doesn't know is **what you're going to do** with the summary. This chapter is about filling in that blank.

---

## 2.1 Purpose: what are you going to do with this?

The best place to start answering "what do I want?" is not the result. It's **the moment the result gets used**.

Here is how one set of meeting notes turns into three different summaries.

| What the result is for | What a good summary looks like |
| --- | --- |
| Your manager makes a decision | The decision to be made and the options first, with the case for and against each |
| A colleague who was away catches up | How the discussion went, where it ended, and what that colleague now has to do |
| You keep a record to look up later | Date, who was there, what was decided, words someone might search for |

To write down a purpose, one sentence is enough. Ask, **"What will the person who receives this do next?"** The answer is the purpose.

> My manager will use this summary to decide this afternoon whether to approve the budget.

With that one sentence in place, the model trims the small talk that has nothing to do with the budget and pulls up the numbers the decision needs. You don't have to tell it "put decisions first" and "cut the chatter" one by one. Tell it the purpose, and it fills in much of the "how" by itself.

### Backwards from the end

Once the purpose is settled, work out the rest backwards from there. First decide on the result you want to get. Then decide what it takes to make it.

1. **Purpose**: what are you going to do with the result?
2. **Output**: for that, what shape does the result need to have?
3. **Input**: to make that, what material does the model need?

People usually start from the other end, with the material. They paste in everything they have and say "organize this". The model then follows the shape of the material, not the shape of what you're trying to do.

---

## 2.2 Output: the shape depends on who receives it

To settle the shape of the output, ask one question. **Who is going to use it next?**

- If **a person** receives it, what counts is where they'll read it and how much time they'll give it. On a phone between meetings, five lines. With care before a meeting, a table and the evidence.
- If **a program** receives it, what counts is a format the program can read. The names of the fields, their order and the kinds of values have to be fixed.

Instructions like "make it a table" or "under 200 words" aren't goals in themselves. They come out of the circumstances of whoever receives the result. So the instruction lasts longer if you write down **the reason along with the format**.

> Keep it to five lines. My manager reads this on a phone between meetings.

With the reason there, the model can follow what you meant even where the rule doesn't quite fit. Say there is something important that simply won't go into five lines. A model that knows about the phone may offer you an attachment instead of letting the summary run long.

### What one example can do

If you can already picture the result, it's often faster to **show one example** than to describe it in words. The last report you were happy with, the form your team uses, even a rough outline you scribbled by hand.

Showing an example is partly a technique for the model's benefit. But underneath, it is **the most exact way of saying "this is what I want"**. We do the same with people. We hand over a sample and say "something like this". So I think the advice to show an example will outlast any particular model.

How many examples work best, and which ones to pick, is another matter. Details like that differ from model to model and change often. They are in appendix A, with a date.

---

## 2.3 Input: what to use, and what not to

Once the output is settled, the input comes into view. There are roughly two kinds.

**One is the material on the page**: the file of meeting notes, the sales data, the customer questions. Here is what needs deciding.

- **Scope**: how far does it reach? (only last month's paying users, only the Seoul branch)
- **Source**: which document do we go by? (the closing statement if there is one, otherwise the daily reports)
- **Exclusions**: what is in the material but must not be used? (draft figures, another team's internal notes)

**The other is the material that isn't on any page**: things you know that aren't written down anywhere in the files.

- This project collapsed last month and was brought back to life.
- This customer is our biggest account.
- In the meeting everyone called it "plan A", but its official name is the "pricing revision".

However smart the model is, it has no way of knowing what is in your head, or how things stand in your company, unless it's written in what you gave it. This unwritten material is what goes missing from instructions most often. The reverse is also true. If something is already written in material the model can see, you don't need to write it again. But if the same word is used with different meanings in different files, you do need to say which meaning applies this time (chapter 7). And if a decision has changed recently, check that the change is written down somewhere in the material. If it isn't written anywhere, the model is likely to follow the old decision (chapter 8).

> **A question to check with**: if I gave only this material to a stranger, could they make the result I want? If not, what else would I have to tell them?

That "what else" is the input your instructions need.

---

## 2.4 When you don't know what you want yet

So far I've assumed you know what you want. In real work, it's rare for that to be clear from the start. We begin with something like "I'd like to make our onboarding a bit better..."

If you force yourself to write specific instructions at that point, the model settles for you what you haven't settled yet. If you happen to like what it chose, fine. But even when it isn't what you would have chosen, it's easy to look at the finished result and feel that it was what you wanted all along.

While you're still looking for what you want, the purpose of your instructions is a different one. **You aren't trying to get a result. You're trying to get your own judgment clear.** What belongs in the instructions depends on what you need right now.

| What you need right now | What the instructions must say |
| --- | --- |
| To gather widely (ideas, options) | How many you need, how different they should be from each other, the limits you really have |
| To choose (A or B) | What to compare them on. Ask "which is better?" with no standard, and the choice gets made by the model's |
| To rule on something (yes or no) | The conditions the ruling rests on. Not "can we launch?" but "does this meet these three conditions?" |
| When the question itself is hazy | Ask the model for **questions first**, not an answer |

The last row matters most. When what you want is hazy, the best instruction looks like this.

> Don't answer yet. First ask me three things you would need to know to do this well, and that I haven't told you.

Now, instead of quietly filling in the blanks, the model shows you where they are. And you are the one who fills them in. You keep hold of the decision and give away only the work of helping you make it.

Sentences you can use as they are, for different situations, are in appendix A.3.

---

## Sorting principles from techniques

Here is this chapter's advice, sorted with the question from the preface. Every chapter from here on has a table like this, except chapter 6. **Principle** means advice kept in the main chapters. **Technique** means advice kept in the appendixes, with a date. **Tool** means a job for a setting, not for instructions.

| Content | Kind | Where |
| --- | --- | --- |
| Find the purpose in the moment the result gets used | Principle | Main chapters |
| Work backwards: purpose, output, input | Principle | Main chapters |
| The shape depends on who receives it, and the reason goes with it | Principle | Main chapters |
| Write down the circumstances that aren't in the material | Principle | Main chapters |
| When what you want is hazy, get questions from the model first | Principle | Main chapters |
| When it's hard to put into words, show an example | Principle | Main chapters |
| How many examples to use, and how to pick them | Technique | Appendix A |
| Sample sentences for each kind of question | Technique | Appendix A |
| Enforcing a format a program can read (JSON schema) | Tool | Appendix B |
| Using headings to keep material and instructions apart | Technique | Appendix A |

One row in the table says "tool". A JSON schema is an agreement that pins down the names of the fields and the kinds of values, so that a program can read the result. Many tools today simply won't let the model produce output that breaks it. So this isn't something to ask for in your instructions. It's a job for a tool, and that is why it's in appendix B, for developers. Chapter 6 looks closely at how to tell the two apart.

---

## The case against: decide too early and you miss a better answer

There is another side to this chapter's advice.

If you fix the purpose and the output too soon and too firmly, you shut out **a better answer** the model could have given you. You locked in "a five-line summary", when a single decision table might have been far more useful than a summary. The smarter models get, the more this costs you.

So please read the advice this way.

- **For work you repeat**, fix the purpose and the output firmly. There is no need to make the same judgment every time.
- **For work you're doing for the first time**, make only the purpose clear and leave the output open. You can even ask: "Suggest the format that would serve this purpose best."

Either way, the **purpose** has to come from you. No matter how good models get, that is not something they can decide in your place.

---

## In short

- Start answering "what do I want?" not from the result but from **the moment it gets used**.
- Work backwards: **purpose, output, input**.
- The shape of the output depends on **who receives it**. Write the reason along with the format, and the instruction will last longer.
- What goes missing from the input most often is **the circumstances that aren't written in the material**.
- When what you want is hazy, get **questions before answers** from the model. The judgment is yours.

---

## Try it

Go back to the instructions you took out in chapter 1.

1. What does the person who receives this result do next? Write the answer in one sentence and put it at the very top.
2. Next to each rule about format (length, tables, lists), write one line answering "why?" If you can't think of a reason, do you really need the rule?
3. Picture a stranger who has been given only this material. If there is something you would have to tell them separately, that is the input your instructions are missing.

---

**Previous**: [Chapter 1. What instructions do](01-what-instructions-do.md) | **Next**: [Chapter 3. What matters more](03-what-matters-more.md)
