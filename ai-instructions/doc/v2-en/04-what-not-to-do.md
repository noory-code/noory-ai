<!-- English draft. Made from ../v2/04-what-not-to-do.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Chapter 4. What must not happen

### In this chapter
- The third question your instructions have to answer: what must not happen?
- How to pick out the real lines from the usual list of prohibitions
- What to write down along with a line: the reason, the range, and what to do instead
- Where the model should stop and ask, and which lines instructions alone can't protect

---

## To begin: the one sentence a new hire could never guess

When you put a capable new hire in charge of answering customers, there is probably something you make a point of saying.

> Don't promise refunds. If a refund looks necessary, pass it to me first.

However smart they are, they can't know this on their own. Why refunds are touchy, what happened last time, who has the authority to decide: all of that is inside knowledge. And even if they knew all of it, how far they may go with refunds isn't for them to settle. Besides, once this line has been crossed, it's hard to go back. A promise made to a customer is difficult to withdraw.

Of all the judgments in chapter 1, "what must not happen" is the most expensive. If you get the others wrong, you fix them. If you get this one wrong, the thing has often already happened.

---

## 4.1 The list of prohibitions and the real lines

Say the instructions for an executive report come with these constraints.

- Required: about 200 words (±20)
- Prohibited: technical terms (for executives)
- Prohibited: personal information
- Prohibited: speculation (data only)

All four sit under the name "constraints". Look again, and they are quite different in nature.

| The constraint as written | What it really is | Where this book covers it |
| --- | --- | --- |
| About 200 words | The shape of the result | Chapter 2. What you want |
| No technical terms (for executives) | Whose standards we judge by | Chapter 3. What matters more |
| No speculation | How to treat claims with weak evidence | Chapter 3. What matters more |
| No personal information | A line that hurts someone when it's crossed, and the crossing can't be undone | This chapter |

Break any of the other three, and you can still ask for a rewrite before it goes out. Personal information is different. Once a report with personal information in it has been shared, there is no way to undo it.

When this book says "what must not happen", it means only things like that one. Two questions tell them apart.

> **If this is crossed, can it be undone?**
>
> **If this is crossed, does someone outside this conversation get hurt?**

If it can't be undone, or if someone gets hurt, it's a real line. One of the two is enough. If neither is true, it's a preference, and preferences can be written the way chapters 2 and 3 describe.

The distinction matters because it protects **the weight of a prohibition**. Write every preference as a prohibition, and the ones that really matter get buried among them. Whether it's a person or a model reading, someone who is handed fifteen "never do this" lines can no longer tell which "never" is the real one.

---

## 4.2 What to write along with a line

Once you've picked out the real lines, you have to write them well. "No personal information" is often not enough by itself. Write three things with it.

### The reason: why the line is there

> Don't put customers' names or contact details in the report. We share this report with an outside partner.

Knowing the reason, the model can put things behind the same line that you didn't think to mention. A model that knows the report goes outside will be careful not only with customers' names but also with a colleague's mobile number, or the name of a product you haven't announced.

### The range: how far the line goes

When a line is blurry, one of two things happens. The model reads it too narrowly and walks across it, or reads it too widely and can't do anything.

> Leave out anything that could identify a person. Grouped figures such as "customers in their 30s in the Seoul area" are fine.

One example that sits right at the edge makes the position of the line much clearer.

### What to do instead: when it reaches the line

If there is a prohibition and no alternative, the model does the most plausible thing it can when it reaches the line. That may not be what you wanted. It takes out some data, the numbers no longer add up, and it fills the hole with a likely-looking estimate.

> If you leave something out because it's personal information, write "[withheld]" in its place, and say at the end of the report how many items you left out.

Pair every "don't" with a "do this instead". A prohibition only closes a road. An alternative shows the way.

---

## 4.3 Where to stop and ask

At the end of chapter 3 I said to have the model ask when values collide. Here that matters even more.

Some things aren't forbidden in themselves, but they **must not be done without your okay**.

- Actually sending an email
- Deleting a file
- Anything where money changes hands
- Changing someone else's schedule or permissions

There is a name for the principle that a person should always review important decisions: "human in the loop". But people read "important decisions" in different ways. This book uses a standard close to the one for finding real lines. If something **can't be undone, or reaches another person**, have the model stop and ask.

> Go ahead and write the draft on your own. I'll send it myself once I've checked it.

Those few words split the work into two stages. The stage that can be undone (the draft) goes to the model. The stage that can't (the sending) stays in your hands. The smarter models get, the wider you can make the first stage. The line in front of the second one doesn't move so easily, because its place is fixed by **who is responsible**, not by what the model can do.

### A default for when it isn't sure

You can't write down every case ahead of time. So there is one more thing worth writing: **which way to lean when in doubt**.

> If you aren't sure this is something we can share, leave it out, and tell me you left it out.

You are making the less harmful mistake the default. It's the same idea as an elevator that stops by itself when the power fails. If leaving something out turns out to be wrong, you can put it back. If putting it in turns out to be wrong, that is hard to undo.

### When there is nobody to ask

When a scheduled task runs by itself before dawn, "ask me" doesn't work. For jobs like that, decide what to do instead of asking.

> If you need my okay and nobody is there to answer, do this. If the step can be undone, take the less harmful option and mark it "provisional". If it can't be undone, or it reaches someone else, don't do it. Write down what needs deciding, and stop.

And settle **who will look at that note, and when**. If nobody does, the work that stopped just disappears.

---

## 4.4 Lines that instructions alone can't protect

If you've read this far, one uncomfortable fact is left. **An instruction is a request, not a lock.**

However clearly you write it, a model will, on rare occasions, cross the line. The instructions are so long that this sentence gets buried. A document it reads has other instructions mixed into it, and the model gets pulled along. A long conversation gets summarized, and the line drops out (chapter 8). Or it simply makes a mistake. New hires do too. That is why companies don't stop at telling a new hire, "Please don't delete the customer database." The new hire never gets permission to delete it in the first place.

If a line really **must not be crossed even once**, don't trust it to instructions alone.

| The line | With instructions | With a tool |
| --- | --- | --- |
| Customer data must not be deleted | "Don't delete anything" | Give read-only access |
| No email goes out without approval | "Ask me before you send" | Put a confirmation step before sending |
| Nothing outside this folder may be touched | "Use only this folder" | Open only that folder |

In security, giving only as much permission as the job needs is called "least privilege". Strictly speaking, it has nothing to do with writing better instructions. It is **a way of not having to rely on them**. Which lines to move to a tool is the subject of chapter 6, and the kinds of tools developers can use are in appendix B.

That doesn't make instructions useless. Fewer lines can be blocked by a tool than you might think, and most still have to rest on instructions and judgment. But knowing **which lines are safe with instructions alone, and which aren't,** is the last principle of this chapter.

---

## Sorting principles from techniques

| Content | Kind | Where |
| --- | --- | --- |
| Of all your prohibitions, keep as lines only those that can't be undone or that hurt someone | Principle | Main chapters |
| Write the reason, the range and what to do instead along with the line | Principle | Main chapters |
| Have the model stop and ask before anything that can't be undone or that reaches someone else | Principle | Main chapters |
| Make the less harmful mistake the default when in doubt | Principle | Main chapters |
| Protect a line that must never be crossed with a tool as well | Principle | Main chapters (more in chapter 6) |
| Strong words like "never" in capitals, or repeating yourself for emphasis | Technique | Appendix A |
| Putting prohibitions at the very top or the very bottom | Technique | Appendix A |
| Limiting permissions, setting up approval steps | Tool | Chapter 6, appendix B |

Strong emphasis used to work rather well. With today's models it can backfire, for instance when the emphasized instruction gets applied far too widely. This varies from model to model, so the details are in appendix A, with a date.

---

## The case against: the more prohibitions, the less use it is

There is also a warning that comes from the opposite direction. **Draw too many lines, or draw them too wide, and the model can't do anything.**

A model that gets instructions full of prohibitions turns cautious. If it isn't sure, it asks. If something is unclear, it leaves it out. If it looks risky, it refuses. Each of these is reasonable. Put them together, and you are answering questions all day and the result is full of holes. There was no point in giving away the work. It's the same with people. A new hire who keeps hearing "don't do this, ask me about that" ends up doing nothing on their own.

This objection is right, and it's why 4.1 matters.

- **Write only the real lines as prohibitions.** Write the rest as preferences, and leave them to the model's judgment.
- **Put stops only in front of steps that can't be undone or that reach someone else.** Don't make it ask every time about work that can be undone and that only you see, like drafting, analyzing and tidying up.
- **Try cutting the list from time to time.** If each prohibition has its reason next to it, you can check whether the reason still holds. If the reason no longer applies, delete the prohibition.

A good list of prohibitions isn't long. It's short enough for every item to carry weight.

---

## In short

- Under "what must not happen", keep only what **can't be undone or hurts someone**. The rest is preference, and chapters 2 and 3 show how to write that.
- When you write a line, write **the reason, the range and what to do instead** with it.
- Before anything that can't be undone or that reaches someone else, have the model **stop and ask**. What fixes the place of that line is where the responsibility sits, not what the model can do.
- For cases of doubt, make **the less harmful mistake the default**.
- An instruction is a request, not a lock. A line that must never be crossed needs **a tool as well**.
- The more prohibitions there are, the less each one weighs. **Keep the list short.**

---

## Try it

In the instructions you use a lot, find every sentence with "don't", "prohibited" or "never" in it.

1. Ask the two questions of each one. If this is crossed, can it be undone? If this is crossed, does someone outside this conversation get hurt? If the thing can be undone and nobody gets hurt, rewrite the sentence the way chapters 2 and 3 describe.
2. For each real line that is left, add a sentence saying what to do instead.
3. Among those, is there one that would be a disaster if it were crossed even once? Think about whether you could block it with something other than instructions. Chapter 6 comes back to this question.

---

**Previous**: [Chapter 3. What matters more](03-what-matters-more.md) | **Next**: [Chapter 5. How to check](05-how-to-check.md)
