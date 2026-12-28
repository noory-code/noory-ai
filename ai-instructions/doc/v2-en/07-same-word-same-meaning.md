<!-- English draft. Made from ../v2/07-same-word-same-meaning.md at commit a5623619. Words and voice: terms-and-voice.md -->
# Chapter 7. Same word, same meaning

### In this chapter
- Why results come out wrong even when the instructions are well written: one word, different meanings
- Why settling what a word means is a decision and not information
- Two questions that tell the words worth agreeing on from the ones you can leave alone
- How to name things, check them, and open the agreement up again

---

## To begin: who are those 120 people?

It's the Monday meeting at a small company that delivers home-cooked side dishes by subscription. The company, the people and the numbers are all made up for this book.

> **CEO**: How many customers did we lose this quarter?
>
> **Marketing**: 120. We're about to send them a coupon to win them back.
>
> **Finance**: Isn't it 45?
>
> **Customer support**: I had 60.
>
> **CEO**: Hold on. Who are those 120 people?

Each of the three was holding a report made by AI. Their instructions were good ones, too, written the way this book describes. There was a purpose, there was what matters more, there was a standard to check against. Only one thing was different.

| Team | "Lost customers", as their instructions had it | Number reported |
| --- | --- | --- |
| Marketing | Customers whose deliveries stopped this quarter | 120 |
| Customer support | Customers who asked about canceling this quarter | 60 |
| Finance | Customers who canceled their subscription this quarter | 45 |

The AI wasn't wrong. All three counted exactly what they were told to count. But when they opened up marketing's 120, 45 were customers who had canceled, and 75 were customers who had pressed "Take a break". If the coupon had gone out, 75 people who had never left would have been told "please come back".

Up to chapter 6, this book was about writing one good set of instructions. This chapter asks whether **the words in those instructions mean the same thing to whoever reads them**.

---

## 7.1 We know things by shortening them

There is a very short story by Borges about a map exactly the size of the empire. It was a perfect map with nothing left out, and later generations let it fall to ruin. A map is useful **because something has been taken out of it**.

Words are like that too. There is always more in the world that we don't know than that we do, and we can't even say everything we know. So we know things by shortening them. The two words "lost customers" keep a few things about a great many customers' circumstances and erase the rest. What was kept and what was erased isn't written on the words themselves.

This shortening is a strength, not a weakness. Once you have the words "lost customers", you don't have to explain every time who you counted and who you left out, and you can go straight on to build the next thoughts on top, like "why we lose them" and "how to keep them". This book also began, in the preface, by agreeing on what "the model" and "instructions" mean.

I don't mean that we can't think without words. A 2024 paper that looked across the neuroscience concludes that language doesn't seem to be a requirement for complex thought. But the same paper is clear that language is a powerful tool for **passing on knowledge**. That is the side this chapter leans on. Giving instructions, after all, is handing your thoughts to someone else.

The trouble is that words **pass on wrong thoughts just as fast**. A word that lumps paused customers in with the ones who left plants the same mistake in every set of instructions that uses it.

### You can change the name, but

In mathematics, too, a name is an agreement. Some books count 0 among the "natural numbers", and some don't. That doesn't change 0, and it doesn't make addition wrong. All that changes is how far the name "natural number" reaches. So it's enough to say up front which way you're using it.

Our work is half like this. A paused customer is taking a break, whatever we call them. They haven't left, and no name can change that fact. The other half is different. **What we do next follows the name.** Call them lost customers, and we send a coupon. Call them paused customers, and we wait. So with the words we use at work, it matters even more to say which way we're using them.

---

## 7.2 Settling a meaning is a decision, not information

Let me put the preface's question here. If the model were twice as smart and could look up everything the company has, would this problem be solved?

Only half of it. The model can find out **the fact** that three teams use the word in three ways. But **which meaning to use** for this coupon won't come out of the files, however many it reads, because all three meanings are written there. If you don't settle it, the model picks one and presents the result in confident sentences. The fork that goes by unnoticed, from chapter 3, is here too.

The other way around, a word that has only one meaning doesn't need to be in your instructions. That is information, and the model can find it in the files. **Only words whose meanings have split** call for a decision.

So is this a fifth question? No. "Lost customers means only the ones who canceled" is the **range** of the input, from chapter 2. The four questions stay as they are. But the answers to all four are written in words, so when a word is off, all four are off at once. However well you put things in order (chapter 3), as in "respecting the customer's choice comes first", it does no good if people don't agree on who the customer is.

### Even in instructions only you use

Words split even without a team, because there are always at least two readers: **the model, and you, three months from now.**

- "Sum up last week's sales." Does last week start on Monday or on Sunday?
- "This is for our regulars." Is someone who has come twice a regular?
- "Show me only the finished work." Finished by me, or finished and confirmed by the other side?

You don't have to spell it out every time. If it's fine for a word to be read another way, leave it alone. Only where a different reading would mean **throwing the result away** do you need a line saying what it means.

If the work you've given to AI is split into several steps, there are more readers still. Each step reads its own instructions, so words split between the steps even when you work alone. That is when appendix C is useful.

---

## 7.3 Words to agree on, and words to leave alone

That said, if you set out to define every word, you'll never start the work. Agree only on the words that get a "yes" to both of these questions.

> **Does this word cross over to other people, or to other instructions?**
>
> **If its meaning changed, would a decision or a number change?**

Words that finance uses only inside finance can stay as they are. Finance counts cancellations because it has to watch when the money stops. Customer support counts the people who ask because it has to watch for the moment when they can still be kept. They answer for different things, so they look at different things, and so their words split. That isn't a mistake to correct. What needs agreement is only **the words that cross a border**.

Software design has dealt with this problem for a long time. Martin Fowler describes a power company where the word "meter" meant, depending on the department, the connection between the grid and a location, the connection between the grid and a customer, or the physical meter itself. And he says that completely unifying the words of a large system is neither feasible nor worth the cost. Instead, you draw a border around how far a word keeps one meaning, and connect the two sides where it crosses.

So what this chapter recommends isn't unification.

> **Divide the work by responsibility, and agree on the words that cross over between the parts.**

---

## 7.4 Three ways to name things

Once you've picked the words to agree on, write them down like this. In this book I'll call it a **word agreement**.

```markdown
## Lost customers
- Meaning: customers who canceled their subscription this quarter
- Not this: customers who pressed "Take a break". We call those "paused customers"
- How it relates to other words: customers whose deliveries stopped = lost customers + paused customers
- Reason: what we do for people who left is different from what we do for people taking a break
- Decided by: the CEO
- Look again: when more and more paused customers don't come back
```

### Don't pick a winning meaning. Split the name

Ask "so who's right?" and two teams lose. Each of the three teams' distinctions had its use. Instead of keeping only one, split them into "lost customers", "paused customers" and "customers who asked about canceling", and nobody loses sight of what they were watching.

### Name things the way people picture them, not after the org chart

Work is divided by responsibility, but names go by something else. A name like "customers managed by Team 2" or "status value 3" loses its meaning when the organization changes. "Paused customers" is something the customer actually did, so a colleague on their first day can picture it at once, and so can a model reading it for the first time. **Let the work follow responsibility, and let names follow the way people think.**

### Always write the "not this" line

Words split at the edges, not in the middle. Everyone agrees that a customer who canceled is a lost customer. What they argue about is the paused ones. Just as chapter 4 gave an example that sits right at the edge of a line, take the one neighbor that is easiest to confuse and write "not this". That line does more work than the meaning does.

### Some words don't settle even with a meaning written down

With words like "the same question", "similar customers" or "an important change", somebody has to make a call each time, however carefully you write the meaning. For words like these, write two things instead of a meaning: **a default for when it's unclear**, and **who looks over those calls**. For example: "If it isn't clear whether it's the same question, count it separately. Once a month, whoever is in charge of customer support looks through the ones that were grouped together."

When appendix C was tried out in the workspace where this book is made, "the same behavior" was a word like that (appendix C.7). That is the only one so far, so I don't know yet how common they are.

Experts call this kind of map, of what there is and how the things relate, an **ontology**. You don't need to know the name. One or two word agreements are plenty to start with.

---

## 7.5 We agree on words so that we can argue properly

Using the same word in the same meaning doesn't mean we should all come to think the same. If anything, it's the reverse.

At the side-dish company, "is it 120 or 45?" vanished the moment they split the name. In its place, the real question came into view.

> **Marketing**: Leave those 75 alone and they'll leave too. We should send the coupon before they drift further away.
>
> **Customer support**: They pressed the button themselves. If we bother them, that's when they'll really leave.

Now they're arguing about something worth arguing about. Both are looking toward the same purpose, a company that customers stay with, and they differ on how to get there. More defining won't settle an argument like this, and it shouldn't. It's one to decide with "what matters more", from chapter 3.

So when people collide, the order counts. **First see whether the words mean different things. Only then weigh the values.** Do it the other way around, and you end up setting priorities over a disagreement that doesn't exist.

---

## 7.6 Check where words cross over, and open them up again

### Writing it down isn't enough

In 1999 NASA lost a spacecraft it had sent to study the weather on Mars. A piece of ground software put out thruster data in pounds, and the side that received it read it as metric. What is worth noticing is that **there was already a document saying to use metric**. The investigation report says that the document wasn't followed, and that testing the whole thing from end to end doesn't appear to have been done.

Words also drift apart quietly, without a disaster on that scale. This next one isn't made up. It really happened in the workspace where this book is made. An AI had built an alert that says when the documents holding our working rules change. It worded the alert "The project instructions have changed." But inside the same tool, "project instructions" was already the name for a different set of documents, and no alert comes when those change. So anyone who saw this wording would come to believe that as long as there was no alert, those documents hadn't changed either. The alert worked as built, and it passed the automatic check, which only looks at whether the wording is the wording that was set. It came to light only when another pair of eyes read the wording before it went out, and it was changed to say which rule documents it meant. When you make up a new name, first look at **whether that word is already being used for something else**.

An agreement has to be visible at the places where words cross over.

- **Write it in one place only.** Copy the meaning into every set of instructions, and one gets corrected while the rest stay behind. In the instructions, write only "for the meaning, follow this document".
- **Have the result show the meaning.** "At the very end, say which meaning of 'lost customers' you counted by, and for what period." Whoever receives it can check right away (chapter 5).
- **If it's a number, count it once.** If everyone takes the figure counted in one sheet, there are fewer places for the meaning to drift in the first place (chapter 6).

### Agreements go stale

The side-dish company sent the coupon to only 45 people and waited for the paused customers. But by the next quarter, 30 of those 75 paused customers hadn't come back in more than three months. This time it was the new name, "paused customers", that was hiding these 30. So the company decided to give "long-paused customers" a name of their own.

This doesn't mean the first agreement was wrong and failed. It was the clear split that let them **see** where it stopped fitting. They had drawn a map, so a road that wasn't on the map stood out. When you see signs like these, open the agreement up again.

- People keep adding explanations in front of the word. ("I mean the customers who *really* left.")
- You followed the agreement, and the result still looks odd.
- Nobody uses it. In that case don't fix it. Delete it.

When you change a meaning, the numbers change from that day on. Write down the date of the change, and don't compare directly with the numbers from before it.

---

## Sorting principles from techniques

| Content | Kind | Where |
| --- | --- | --- |
| When a word's meanings have split, settle which one to use | Principle | Main chapters |
| Agree only on words that cross over and that change a decision | Principle | Main chapters |
| Don't pick a winning meaning. Split the name | Principle | Main chapters |
| Write the "not this" line and the reason along with it | Principle | Main chapters |
| When people collide, check first whether the words mean different things | Principle | Main chapters |
| The meaning of a word that has only one | Left to the model | If the model can see the files, leave it out of the instructions |
| Finding the words that have split | Given to the model as a job | The wording in appendix C.4 |
| Calculating the same number in one place | Tool | Chapter 6 |
| Doing it as a team in seven steps | A method to follow | Appendix C |

---

## The case against

### People can work together even when the meanings differ

The sociologists Star and Griesemer studied a zoology museum in Berkeley in the early twentieth century. Scientists, amateur collectors, trappers and university administrators all took part for reasons of their own, and the work still went well. The two wrote that **consensus is not necessary for cooperation**.

This objection is right, and it keeps this chapter's ambitions in check. Not everyone has to think the same. But this museum, too, had some things it had agreed on: the methods for collecting specimens and the forms for recording them. Their reasons differed, but **the shape of what crossed over** was the same. That is as far as this chapter goes, too.

And if you're still looking for what to make, put off even that. There are times when leaving the meanings slightly apart brings in more ideas.

### Deciding on words is also power

A word agreement isn't neutral. When the meaning of the loudest team becomes official, what the other teams were watching disappears from the reports. What if they had settled "lost customers" by finance's meaning alone and stopped there? Say that all 45 who canceled had asked first. Then 15 of the 60 who asked are customers who changed their minds. Those 15 would have been recorded nowhere, and the work customer support did to keep them would have disappeared with them.

There is no way to get rid of this problem, only ways to make it smaller. Split the name, and write the "not this" line and the reason, so that whoever was left out **can point to what is missing**.

---

## In short

- Even with good instructions, results come out wrong **when the same word means different things**. It's harder to notice, because the AI hasn't made a mistake.
- Words are shortened things. They pass thoughts on fast, and they pass on wrong ones just as fast.
- A model can find out that the meanings have split, but **which one to use is your decision**.
- Don't try to agree on everything. Among **the words that cross over**, only **the ones that change a decision** need it.
- Don't pick a winning meaning. **Split the name**, and write the "not this" line.
- We agree on words **so that we can argue properly**. See first whether the words mean different things, and only then weigh the values.

---

## Try it

Take out the instructions you polished in chapter 6 again. This time look at the words, not the sentences.

1. Circle one word that the result hangs on, and ask the model in a new conversation: "In these instructions, what did you take '___' to include, and what did you take it to leave out?" If that matches what you mean, leave it as it is.
2. If it doesn't, add one "not this" line to the instructions.
3. If a colleague uses the word too, ask them the same question. If your answers split, then before you ask who is right, try splitting the name in two. Appendix C shows how to go on from there as a team.

---

## Sources

These are the materials this chapter leans on, checked on December 22, 2026. The story of the side-dish company is made up. The "project instructions" alert really happened.

- On Borges, On Exactitude in Science (1946): https://en.wikipedia.org/wiki/On_Exactitude_in_Science
- Fedorenko, Piantadosi, Gibson, Language is primarily a tool for communication rather than thought (Nature, 2024): https://mcgovern.mit.edu/wp-content/uploads/2024/08/s41586-024-07522-w.pdf
- Wolfram MathWorld, Natural Number (conventions that include 0 and conventions that don't): https://mathworld.wolfram.com/NaturalNumber.html
- Martin Fowler, Bounded Context: https://martinfowler.com/bliki/BoundedContext.html
- Tom Gruber, Ontology: https://tomgruber.org/writing/definition-of-ontology/
- NASA, Mars Climate Orbiter mishap investigation, Phase I report (1999): https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf
- Work retrospective R-00000255 in this book's own repository (August 10, 2026, on the wording of the "project instructions" alert; in Korean): https://github.com/noory-code/noory-ai/blob/main/.stage/official/work/archive/retrospectives/R-00000255.md
- Star, Griesemer, Institutional Ecology, 'Translations' and Boundary Objects (1989): https://lchc.ucsd.edu/MCA/Mail/xmcamail.2012_06.dir/pdf9c9GCk7iGm.pdf

---

**Previous**: [Chapter 6. Instruct, enforce, or leave it?](06-instruct-enforce-or-leave.md) | **Next**: [Chapter 8. Context, what is in front of the model](08-context-in-front.md)
