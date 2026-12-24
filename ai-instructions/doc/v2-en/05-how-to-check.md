<!-- English draft. Made from ../v2/05-how-to-check.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Chapter 5. How to check

### In this chapter
- The fourth question your instructions have to answer: how do you know it went well?
- Why a standard for checking is what makes instructions clear
- Who should check: the model, a tool, or a person
- How to improve instructions from a record, not from a feeling

---

## To begin: can you answer "did it go well?"

You gave the AI a job and got a result back. Did it go well?

Strangely, this is often hard to answer right away. The result is smooth, it's plausible, and it's more or less what you had in mind. But ask yourself "is this right?" and you have no particular grounds for saying yes. You read it, and it looked fine. That's all.

Asking the model doesn't help. "Did you meet all the requirements?" Most of the time the answer is "Yes, I've met them all." The model isn't lying. It's just that nobody decided what meeting them would mean.

**If you never decided how to check a job, you can't even tell whether it's finished.** This chapter is about keeping that standard in your instructions.

---

## 5.1 A standard for checking is what makes instructions clear

When people hear "give clear instructions", they usually think of detailed ones. Write the role, write the steps, write the tone. The fewer blanks you leave, the clearer it must be. With today's models that idea doesn't fit very well. As I said in the preface, when you write down things the model does by itself, the instructions get longer and nothing changes. Sometimes the one line that matters gets buried among the rest.

So what does make instructions clear?

> **The better you can tell whether the result is right, the clearer the instructions are.**

Never mind how many lines you wrote, or which items you filled in. What counts is **whether you can say pass or fail when the result comes in**.

| Hazy instructions | Instructions you can check |
| --- | --- |
| Analyze this in detail | For each of the three products, give the percentage change from last month and one reason for it |
| Make it easy to read | Write it so that a new hire seeing this for the first time can understand it without any other material. Spell out each abbreviation the first time it appears |
| Give me some good ideas | Give me only ideas I could carry out in two weeks on a budget of $1,000. For each one, add what it would cost and the first step |

The instructions on the right are longer, but that isn't what makes them good. They're good because when the result comes in, you can **point to what's wrong**: "the percentage is missing", "this abbreviation isn't spelled out". What you can point to, you can fix. And what you can fix comes out right from the start next time.

### Write the checklist before you hand out the job

A checklist is a handy way to write down your standards for checking. What matters is **when** you write it.

If you set the standard after you've seen the result, the result pulls the standard along with it. When what you got looks plausible, "good enough" becomes the standard. So write it down before you see any result, at the time you give the job. Then the model works with the standard in view, and you look at the result with the same one.

In chapter 2 the order was purpose, output, input. The standard for checking goes in right after the purpose. Settle the purpose, then settle **what you would have to see to say the purpose was met**, and the output and input follow almost by themselves.

---

## 5.2 Who checks?

Once there's a standard, the next question is who checks against it. There are three candidates.

| Who | What | Examples |
| --- | --- | --- |
| **A tool** | What can be told apart mechanically | Word count, format, whether required fields are there, whether the code runs |
| **A person** | What needs judgment | Whether the conclusion is right, whether this tone is okay for a customer, whether it can be used right away |
| **The model** | What lies between: a pass over the result to see if anything was missed | Looking again to see whether it skipped an item on the checklist |

Let's start with the last row, the model checking itself. If you tell it, "When you're done, go through the checklist once more," it will quite often find something it skipped and fill it in.

But self-checking has a clear limit. **It is grading a result with the same judgment that made it.** Whatever it misunderstood at the start, it goes on misunderstanding while it checks. It's a bit like how hard it is to see the typos in your own writing. Rather than ask in the same conversation, open a new one and give it only the standard and the result. That works somewhat better (chapter 8).

So I'd divide it like this.

- **Give a tool the standards a machine can judge.** For something like "under 100 words", keep the limit in your instructions, but leave the counting to a tool and not to the model. Have the format checked by something that checks formats. Chapter 6 covers this in detail.
- **Keep the standards that need judgment in human hands.** And always do so in front of what chapter 4 called things that can't be undone.
- **Use the model's self-check to fill the space between.** Don't let it be the only check.

### Work with a right answer, work without one

Not everything can be checked with a checklist. Work that has a right answer and work that doesn't are checked in different ways.

- **Work with a right answer**: cleaning up data, sorting customer questions, fixing code. It's fairly easy to tell right from wrong. Checklists and tools fit well.
- **Work without one**: a slogan, a plan, a proposal for a strategy. Whether it's good depends on taste and circumstances. Here, rather than pass things through a checklist, it works better to **lay several versions side by side and choose**. And if you write down why you chose the one you did, that reason becomes the "what matters more" (chapter 3) of your next instructions.

---

## 5.3 Improve from a record, not from a feeling

Instructions aren't finished in one go. It's better to start with the minimum and fill in what's missing, one piece at a time, as you use them.

The question is **what you look at when you change them**. Say you changed a recipe, and all you have left is a feeling that it "somehow tasted better". You can't make that taste again. Instructions are the same.

### What to record

You don't need elaborate measuring tools. Some things are easy to record.

- **How much did you rewrite?** Did you use the AI's result nearly as it was, or did you write most of it again? In this book I'll call this the "rework rate". It's the most honest measure there is.
- **How much did you take?** Out of ten ideas, how many did you actually use? This suits work without a right answer.
- **Where did it go wrong?** Collect the cases you weren't happy with. This is the mistake log, which comes next.

### A mistake log

The most common trap in changing instructions is **fixing one problem and creating another**. The tone was too stiff, so you added "make it softer", and now an important warning sounds as if it hardly matters.

A mistake log guards against this. The idea is simple.

1. When a result is wrong, save the case, including the input. Put in one or two that came out well, too.
2. Each time you change the instructions, run the saved cases again.
3. See whether what used to be wrong is now right, and whether what used to be right still is.

Developers will recognize this as a regression test. But you don't have to be a developer to do it. Three or four inputs that went wrong and one or two that came out well, saved in a notes app, are enough. Answers vary a little even for the same input, so if the instructions matter, run each case two or three times.

### One thing at a time

When you change your instructions, change **only one thing at a time**. Change three at once, and if the result gets better, you won't know which one to thank. If it gets worse, you won't know which one to blame. And leave one line saying why you made the change. As I said in chapter 3, nobody can delete a rule when the reason wasn't kept.

---

## 5.4 You can only check what shows its evidence

Finally, to be able to check, there has to be **something to check** inside the result.

"Revenue is up 12% on last year." It's hard to tell whether that's right, because you don't know where the 12% comes from. If it says "up 12%, based on the closing statements for January to November", you open the closing statements.

This principle, that a result should show its evidence, matters more as models get smarter, not less. The more plausible the result, the harder it is to tell right from wrong without the evidence.

> For every figure and claim, show which document it comes from. Where you inferred something that isn't in the material, mark it "inferred". If a word can be counted in more than one way, say which meaning you used this time.

These few sentences turn the result into **something that can be checked**. They also pick up a thread from chapter 3: when the evidence for a claim is weak, marking it is better than cutting it.

---

## Sorting principles from techniques

| Content | Kind | Where |
| --- | --- | --- |
| Instructions are clear when you can tell whether the result is right | Principle | Main chapters |
| Settle the standard for checking before you see the result | Principle | Main chapters |
| What a machine can judge goes to a tool, what needs judgment goes to a person | Principle | Main chapters (more in chapter 6) |
| For work without a right answer, compare several versions and choose | Principle | Main chapters |
| Record how much you rewrote, how much you took, and where it went wrong | Principle | Main chapters |
| Save the cases that failed and run them again after every change | Principle | Main chapters |
| Change one thing at a time, and keep the reason | Principle | Main chapters |
| Have the evidence show in the result | Principle | Main chapters |
| A three-line review sheet | Technique | Appendix A |
| Opening two chat windows to compare side by side | Technique | Appendix A |
| Running checks automatically (for developers) | Tool | Appendix B |

---

## The case against: only what's easy to measure gets better

There is another side to this chapter's advice too. **If you go by what can be checked, only what is easy to check gets better.**

Make a checklist, and the model gives you a result that passes the checklist. All three products are in there, the percentages are in there, the word count is right. Then you read it, and it's no use at all. What really mattered, "so what should we do?", wasn't on the checklist. There is an old warning that when a measure becomes the goal, it drifts away from the thing it was meant to measure. It applies here too.

This objection is right. So please read the chapter's advice this way.

- **A checklist is a floor, not a ceiling.** If the result fails, it certainly isn't good. If it passes, that doesn't mean it is.
- **Put one question that needs judgment at the very top.** "Could I use this as it is, without changing anything?" Only a person can answer that, which is exactly why it matters most.
- **Watch the record for odd signals.** If everything passes the checklist and the rework doesn't go down, the checklist is measuring the wrong thing.

---

## In short

- Instructions are clear when **you can tell** whether the result is right. It isn't about length, or about how many items you filled in.
- Write down the standard for checking **before you see the result**, when you give the job.
- Give what a machine can judge to **a tool**, and what needs judgment to **a person**. The model's self-check is only a help.
- For work without a right answer, **lay several versions side by side**, choose, and keep the reason for your choice.
- Improve instructions from **a record**. Save the cases that failed, and change one thing at a time.
- You can only check a result when its **evidence** shows.
- A checklist is a floor. At the top, put "could I use this as it is?"

---

## Try it

Take out one of the sets of instructions you use a lot.

1. Looking at a result from these instructions, can you say "pass" or "fail"? If you can't, write three lines on what you would have to see to call it a pass.
2. Of those three, which could a machine judge, and which need a person?
3. Can you think of a time when you weren't happy with what these instructions gave you? Save that input. It's the first case to run the next time you change them.

---

**Previous**: [Chapter 4. What must not happen](04-what-not-to-do.md) | **Next**: [Chapter 6. Instruct, enforce, or leave it?](06-instruct-enforce-or-leave.md)
