<!-- English draft. Made from ../v2/03-what-matters-more.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Chapter 3. What matters more

### In this chapter
- The second question your instructions have to answer: what matters more?
- How to put good things in order
- What to keep instead of a role: whose standards do we judge by?
- Deciding ahead of time what to do when values collide

---

## To begin: two drafts, both fine

Your service has just been down. You asked AI for a notice to customers, and you have two drafts.

- **Draft A** explains the cause and the recovery accurately, leaving nothing out. It's a little long and a little stiff.
- **Draft B** is short and warm. It apologizes and tells customers only what they need to do now. The cause is just "a system problem".

There is nothing wrong with either. Which one is better depends on **what matters more**. If customer data was affected, it's probably A. If the site was slow for a few minutes, it's probably B.

The model can write both. What it doesn't know is which one is right this time. That depends on how things are at your company, on your relationship with your customers, and on your own values. This chapter is about keeping that judgment in your instructions.

---

## 3.1 What matters more only shows at a fork

You often see a line like this in instructions.

> Be accurate, concise and friendly.

It isn't a bad line. But it tells the model next to nothing. Nobody dislikes writing that is accurate, concise and friendly. The model was already trying to write that way before you said so.

The moment you really need this line is **when you can't have all three**. To be accurate it has to get longer. To be concise it has to lose an important detail. That is a fork in the road. The model has to take one path, and the line above doesn't say which.

So writing down what matters more isn't a matter of listing good things. It is **putting good things in order**.

> Accuracy comes before brevity. Even if it gets longer, don't leave out the figures or the cause.

This does far more work than the first line, because it says which way to go at the fork.

### A question to check with

There is a way to tell whether a value in your instructions is really doing any work.

> **Would anyone want the opposite?**

Nobody wants the opposite of "accurate". Nobody asks for "inaccurate". So on its own the word decides nothing. But plenty of people would want the opposite of "accuracy over brevity", which is "brevity over accuracy". So that sentence does some work. Only a sentence whose opposite makes sense passes on a judgment.

---

## 3.2 Write the order and the reason together

Instructions for writing a report often include a list of rules like this one.

- Don't read correlation as causation (two things moving together doesn't mean one causes the other)
- Every claim needs data behind it
- In reports for executives, the conclusion comes first

A list like this easily gets pushed into the "if there's time" section. Yet this list is exactly **the standards you judge by, the ones the model can't set for you**. If anything, it should be among the first things you write.

In this form, though, it's only half as useful as it could be. The rules are there. **What goes ahead of what, and why,** is missing. Here is the same content again, with the order and the reasons showing.

| Only the rule | With the order and the reason |
| --- | --- |
| Don't read correlation as causation | A reading that isn't wrong comes before a reading that is interesting. This report moves a budget. |
| Every claim needs data behind it | If the evidence for a claim is weak, don't cut the claim. Mark it "unconfirmed". If you cut it, nobody will know the claim was there. If you just mix it in, it will be read as fact. |
| In reports for executives, the conclusion comes first | The reader's time matters more than a complete explanation. Executives often read only the first paragraph. |

Adding the reason improves two things.

The first is what we saw in chapter 2, when we added a reason to the format. Where the rule doesn't fit, the model is less lost. A model that knows only "conclusion first" will make up an awkward conclusion when there isn't one yet. A model that knows "because the reader's time matters" can write "There is no conclusion yet" on the first line.

The second is that whoever edits these instructions later can tell whether a rule is safe to delete. A rule with no reason attached can't be deleted by anyone. It just stays, and rules like it pile up, followed by people who don't know why.

---

## 3.3 By whose standards?

You've probably heard the advice to start your instructions with a role, like "You are a data analyst with ten years of experience." This book doesn't treat that as a principle. As I said in the preface, today's models find the right tone without a role, and in many cases an expert role doesn't make the result much better.

Before you delete the role, though, look inside it. There is **one thing in there that does need to stay**: by whose standards are we judging?

"A data analyst with ten years of experience" is quietly saying something like this.

- Look at this with the eyes of someone who won't let a statistically weak claim slip by.
- Care less about the number itself than about what it means for the business.

What this gives the model is a **yardstick for telling good from bad**, not a mask to wear. In that case, it's more exact to skip the mask and write down the yardstick.

> The finance team will review this analysis. What they dislike most is a number with no clear source, and they prefer the original figure to a rounded one.

Now the model isn't judging "like a data analyst". It is judging by **what the people who will receive this consider a good result**. In chapter 2, the shape of the output depended on who receives it. Here we go one step further. Quite often **what counts as good** depends on them too.

### When there is more than one standard

In practice, the result often goes to more than one person. Marketing writes a press release, the legal team reviews it, and the CEO gives the final approval. Three people's standards are in play.

Rather than list them all, write down **whose standard is final**.

> If publicity and legal safety collide, go with the legal team's standard. We can polish our publicity another day, but once a press release has gone out, that can't be undone.

The reason is doing work here too. A model that knows it "can't be undone" will also be careful with risky phrases the legal team never mentioned.

Before you put them in order, though, check one thing. **Are the standards really colliding, or are people using the same word to mean different things?** If it's the second, you don't need an order. You need to agree on the word (chapter 7).

---

## 3.4 Decide ahead of time what happens when values collide

Say two teams in the same company have goals that run into each other.

- Finance wants to cut AI costs by 30%.
- Marketing wants the content it makes with AI to score 4.5 out of 5 for quality.

Use a cheap model and the cost drops, but so does the quality. Use a good one and the quality rises, but so does the cost. The first thing to look at is **the order of the company's core values**. If this company puts customer trust ahead of saving money, a compromise follows from that order. Content that customers use to decide on a purchase, like product comparisons, gets the good model. Light content, like social posts, gets the cheap one. Because the company had settled what comes first, it could also see where to split.

It sounds like a story about organizations, but it applies just as well to a single page of instructions. Values collide there all the time. And when they do, there are roughly three things you can do.

| Way | When | What to keep in the instructions |
| --- | --- | --- |
| **Settle it by order** | When it's clear which comes first | "A comes before B. The reason is ..." |
| **Settle it by case** | When the answer depends on the situation | "A if customers will use it to make a decision, B if it's a light notice" |
| **Have it ask** | When it's hard to settle ahead of time, or there is a lot to lose if it goes wrong | "If the two collide, don't decide alone. Tell me what the options are first" |

The third is especially important. Rather than stop at a fork, a model often picks a path and presents the result in confident sentences. So it's easy to go by without ever knowing there was a fork. **One line, "if they collide, tell me",** takes a judgment the model was making in silence and puts it in front of you. It won't catch the forks the model passes without noticing. But which forks you want to settle yourself is your part to say, however good models get.

Which way to choose depends on what you lose if it's wrong. If a mistake is easy to fix, write down the order and let the model take it from there. If it's hard to undo, have it ask. This is where the chapter touches the next one, on what must not happen.

---

## Sorting principles from techniques

| Content | Kind | Where |
| --- | --- | --- |
| Don't list good things, put them in order | Principle | Main chapters |
| Attach a reason to the order | Principle | Main chapters |
| Instead of a role, write whose standards apply | Principle | Main chapters |
| If there is more than one standard, write whose is final | Principle | Main chapters |
| For values that collide, settle on one of the three: by order, by case, or ask | Principle | Main chapters |
| Roles such as "like an expert with ten years of experience" | Technique | Appendix A |
| Resolving conflicts between the goals of several jobs across an organization | A method to follow | Appendix C |

This doesn't mean roles are always useless. Sometimes a role still earns its place, for example when **the role is the result**, as with a partner for interview practice. That isn't "judge it this way" but "make me this", so it belongs under "what you want" in chapter 2.

---

## The case against: putting values in order is too simple

The strongest objection to this chapter is this one. **Real values have no fixed order.**

Suppose you wrote "accuracy comes before brevity". Now suppose that making the report 1% more accurate makes it three times longer. Does accuracy still come first? Most people would say no. Human judgment doesn't run on "A always before B". It runs on something like "B, if losing a little of A gets me a lot of B". Write the order down too rigidly, and the model may follow it so faithfully that it makes a choice you never would.

This objection is right. So please read the chapter's advice this way.

- **The reason comes before the order.** A model that knows the reason doesn't follow the order mechanically. It can weigh things in the light of that reason.
- Where a number can settle it, **write the number**. "If the report runs over two pages, move the detailed evidence to an appendix."
- Where the weighing is hard and there is a lot to lose, **have it ask**. That is the third way in 3.4.

And one thing remains. That you can't settle on a single order **is no reason to write nothing**. If you write nothing, the weighing still happens. It just happens by the model's standards instead of yours.

---

## In short

- What matters more only shows at **a fork** between good things. Don't list them. Put them in order.
- Only a sentence whose opposite somebody might want passes on a judgment.
- Attach a **reason** to the order. Then the model can follow what you meant in unfamiliar situations, and whoever edits it later can judge too.
- Instead of giving a role, write **whose standards to judge by**. If there is more than one, write whose is final.
- For when values collide, decide whether to settle it **by order, by case, or by having it ask**.

---

## Try it

Take out one of the sets of instructions you use a lot.

1. Look for words like "accurate", "friendly" and "detailed". Would anyone want the opposite? If not, what would the word have to collide with before it meant something? Write the order of those two in one line.
2. If there is a role ("like an expert in ..."), delete it. What standard were you hoping the role would carry? Write that in one line instead.
3. Is there a fork in these instructions where the model has probably been choosing in silence? Decide whether to have it ask you there, or to tell it now which comes first.

---

**Previous**: [Chapter 2. What you want](02-what-you-want.md) | **Next**: [Chapter 4. What must not happen](04-what-not-to-do.md)
