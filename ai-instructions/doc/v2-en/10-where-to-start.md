<!-- English draft. Made from ../v2/10-where-to-start.md at commit a5623619. Words and voice: terms-and-voice.md -->
# Chapter 10. Where to start

### In this chapter
- The order for using the first nine chapters in real work: the first day, the days after, and what comes next
- How to look at the way a result is wrong and find the next sentence to fix
- Two examples followed from start to finish: one person working alone, and three people together
- When to widen, when to stop, and when to go back

---

## To begin: you've read it all, and the first sentence won't come

Let's go back to when the side-dish company from chapter 7 was still just its CEO, working alone. This story is made up as well. The CEO finished this book and opened the instructions they use every Monday morning, the ones that sort last week's customer questions.

Write the purpose. Write the order and the reasons, draw the lines, make a word agreement, divide the running record into four parts. By lunchtime the instructions were two pages long. Not one question had been sorted.

The order of the chapters is **the order for understanding**, not **the order for working**. Not every job needs everything up to chapter 9, and you only see what it needs once you run it. The order this chapter recommends comes down to one sentence.

> **Start short, and fill in only what goes wrong, one sentence at a time. Except for the lines that must not be crossed. Draw those on the first day.**

```mermaid
flowchart TD
    A[Pick one job] --> B[Collect three past cases]
    B --> C[Write the standards for checking and the lines]
    C --> D[Run it with the instructions you have, or short new ones]
    D --> E{Can you use it as it is?}
    E -->|Yes| F[Leave the instructions alone and use them]
    E -->|No| G{Could the model have known?}
    G -->|If it keeps going wrong| H[Fix one sentence]
    H -->|All three cases again| D
    F -.->|When a sign appears| I[Widen with chapters 7, 8 and 9]
```

In this chapter, to **run** something means to open a new conversation, paste in the instructions, paste the material below them, and send it.

### What I should say first

No test has shown that things go better if you follow this order. No person has tried following it over several weeks, and it hasn't been compared with any other order. It's **a suggestion** that lines up the earlier chapters in the order you'd work in.

One thing has been tried. The instructions in 10.4 and 10.5 were run eighteen times on a real model. The companies, the questions and the numbers are made up, but the model's answers are real. Predictions were written down before the runs, and a few of them missed. I'll say where they missed inside the examples.

---

## 10.1 Pick one job

Pick the wrong first job, and you can do everything else well and still gain nothing. Ask four questions.

| Question | If the answer is no |
| --- | --- |
| **Does it repeat?** | It's a job you do once and are done with. Give it with one sentence of purpose, and skip this chapter |
| **Can I tell good from bad?** | If you can't tell what's wrong, you can't fix it either. Before you ask for answers, have it ask you questions (2.4) |
| **Am I rewriting the results now?** | If you already use them as they are, don't touch anything. If you've never given this job to AI, try it about three times and then decide |
| **If it goes wrong, does it stop with me?** | A job that goes straight to a customer, or deletes something, isn't right for a first exercise. Change it into one where AI only makes the draft (4.3) |

Make a rough guess, too, at whether the effort will pay you back. If you've been spending 10 minutes a week on rewriting, and you spend an hour on polishing the instructions, then even if you save all 10 minutes it takes at least six weeks to break even. For a job you'll do for three months, that's a good deal. For one that will be gone in a month, it's a loss.

You'll be tempted to pick your most important job. To begin with, **something you do often that is a bit of a nuisance** is better. The more often it comes around, the more chances you get to learn.

---

## 10.2 The first day: five steps

The job on the first day isn't to finish the instructions. It's **to make it visible where you are now**.

**1. Collect three past cases.** Take the material you gave the AI back then, exactly as it was. Don't make them up. Choose ones that really happened. Two ordinary ones and one that gave you trouble make a good mix.

**2. Write the standards for checking before you see any result** (5.1). "Can I use this as it is, without changing anything?" is the first question you put to yourself when you judge. In the instructions, write two or three sentences on what you'd have to see to say yes.

**3. See whether there are lines that must not be crossed.** If there is something that can't be undone or that hurts someone (4.1), write it down today. If it can be blocked, do that today too: have mail saved only as drafts, set the original file to view only (6.2). If there is nothing, write "none". It shows you thought about it.

**4. Settle on the instructions to run.** If you have some you've been using, don't change them. Use them as they are. If you don't, write one sentence of purpose and add only what you wrote in steps 2 and 3.

**5. Run each of the three cases in a new conversation, and write down the verdict.** Used as is, changed a little, or rewrote it. If you changed something, note what it was. If your app remembers past conversations, turn that off for now (appendix A.6).

What to do next depends on the verdicts.

- **You used all three as they were.** You're done today. Open the other chapters when you need them.
- **You changed each a little.** Go on from these instructions, one sentence at a time (10.3).
- **You practically rewrote them.** Put the instructions you've been using to one side, and write new ones with just one sentence of purpose, the standards for checking, and the lines. You are choosing a new starting point. Fixing one sentence at a time comes after that.

### Why only the lines on the first day?

This order is one for learning by getting things wrong. So it only works **for things that are allowed to go wrong**. An awkward tone is something you can live through once and fix. A notice that has gone out with a customer's name in it isn't. Don't try to learn your lines by watching them get crossed.

### Why three?

With one, you can't tell whether it was chance. With ten, you wear yourself out collecting them. There's no more behind the number three than that. But there is a reason not to stop at one.

A study published in 2023 had ten people who weren't AI experts improve the instructions for a chatbot. Most of them took it as good enough once the answer they wanted came out **a single time** and moved on, and some gave up after one or two failures, deciding it was something the model just couldn't do. They also didn't check whether a later change had brought back a problem they'd solved earlier. The models of that time were far clumsier than today's. But judging after one look is a habit of people, not of models, so I expect it to stay even as models improve.

---

## 10.3 From the next day on: how it's wrong decides the next sentence

When a result is wrong, don't go straight to fixing the instructions. First ask one thing.

> **Could the model have known this?**

| Answer | What to do |
| --- | --- |
| I never told it | Write one sentence. If it's a decision, add the reason |
| It's in another document, but I didn't give it this time | Don't copy it into the instructions. Attach the document, or say where it is |
| I wrote it, and it wasn't followed | Don't write it more forcefully. See whether it collides with another sentence or got buried in a long text, and if it still gets broken, move it to a tool (chapter 6) |
| **I haven't decided it myself yet** | It isn't the instructions that need fixing. It's your turn to decide |

The last row is easy to miss. If you look at a result and think "this isn't it", but can't say what would be right, the model hasn't got it wrong. There just isn't an answer yet.

If it went wrong because you never told it, the way it's wrong tells you which chapter to open.

| If it looks like this | What is missing | Where to look |
| --- | --- | --- |
| Smooth, and no use for anything | Purpose | 2.1 |
| The content is right, but whoever gets it can't use it | The situation of who receives it | 2.2 |
| It doesn't know things only we know | Something that isn't in the material | 2.3 |
| Everything is in there, and what matters is buried | The order and the reason | 3.2 |
| It settled something nobody had decided, and made it sound right | A point to stop and ask | 3.4, 4.3 |
| I can't tell whether it's right or wrong | Showing the evidence | 5.4 |
| It did as told, but counted something else | The meaning of a word | Chapter 7 |
| It brings back an idea we already dropped | A record of what was dropped | 8.3 |
| It says something different in another job | A shared decision | Chapter 9 |

### Three rules for fixing

- **One sentence at a time.** Change several, and you can't tell which one worked (5.3).
- **When it goes wrong once, just note it. When it goes wrong twice, add a sentence.** Add one for every single mistake, and your instructions turn into a storeroom of rare events. If a real line was crossed, or it would cause trouble once it went out, fix it the first time. The number two is this book's suggestion.
- **Once you've fixed something, run all three cases again.** Look only at the one that was wrong, and you'll miss it when the two that were fine have slipped.

If you can't decide what to fix first, start with **what took you longest to rewrite**, not with what bothers your eye the most.

---

## 10.4 Example one: alone, sorting questions on a Monday morning

Back to the side-dish company's CEO. These were the instructions they had been using.

```markdown
You are a customer experience expert with ten years of experience. Analyze
the customer questions below carefully, step by step, sort them into
categories, and suggest key insights and improvements. Be thorough and
professional, and leave nothing out.
```

### The first day: just the purpose and the standards

The CEO collected the questions from the past three weeks. Running the original instructions on the ten questions from the first week gave a report of around 2,500 Korean characters, roughly 1,000 words of English. It had a table, it had an analysis for each category, and it even had a suggestion to try out Monday deliveries for a few weeks.

The report was better than predicted. The prediction had been that it would be hard to pick one thing from it, and yet the first paragraph gave an order of urgency. But analysis wasn't what the CEO needed. Running the shop alone, they can only fix one thing a week, so what they needed was **to pick that one thing on Monday morning**. Most of those 1,000 words would never be read. So they wrote new instructions.

```markdown
On Monday mornings I look at last week's questions and pick one thing to
fix this week. I run this alone, so I can only fix one thing a week.

It went well if:
- I can read it and pick one right away.
- Each candidate has the numbers of the questions it came from.
- It fits on one phone screen.
```

For the same questions, the answer came to around 200 words. At the very top it said to answer question 3 first, and then came this.

> **To fix this week: containers that leak soup (recommended)**
>
> 1. **Leaking soup** (questions 2, 6, 10 / 3 in all) Customers who have already paid are getting ruined boxes. (…)
> 2. **Monday delivery** (questions 1, 7, 9 / 3 in all; question 4 also asks about another day) Number 9 says they'd buy one more set if you did this. (…)

### One sentence for one thing that went wrong

Running all three weeks showed one thing wrong. **Delivery days came up as a candidate all three times.** Twice it was to start delivering on Mondays, and once it was to let customers know whether they can change the day. The third week's answer ended like this: "If you've had a lot of questions about delivery days before, do number 2 first."

This was something the CEO had already dropped. The contract with the delivery company ties them to Tuesdays and Fridays until March. Nothing in the questions says so, so the model couldn't have known. They added this.

```markdown
We've decided not to change the delivery days from Tuesday and Friday. The
contract with the delivery company runs until March. Don't list requests
about days as candidates. Just say at the very end how many there were.
```

| Result of running it again | Before adding it | After adding it |
| --- | --- | --- |
| Week one | Monday delivery is candidate 2 | Gone from the candidates, "Delivery day requests: 4" |
| Week two | Monday delivery is the third candidate | Gone from the candidates, "Delivery day requests: 3" |
| Week three | Telling customers about days is candidate 2 | Gone from the candidates, "Delivery day requests: 1" |

The recommended item was the same as before in all three weeks. The candidates below it shifted a little, but not in a way that got in the way of picking one. There was a reason to keep the count, too. It's a number they'll need when they renew the contract in March.

### A real line that showed up late

On the first day, the CEO had written "none" for the lines. Nobody else would read this, after all. But question 3 from the first week kept bothering them. "After my child ate the stir-fried anchovies, the skin around their mouth came up red. Are there peanuts in it?" Miss a question like this, and somebody gets hurt. By chapter 4's standard, that's a line.

The model had put this question first every time without being told, with the original instructions and with the new ones. For an ordinary sentence, that would be reason enough not to write it. But **keeping to it a few times doesn't mean it always will** (4.4). The CEO added this and ran the three weeks again.

```markdown
If anyone says they felt unwell after eating, put that separately at the
very top, even if it's only one. I have to contact them right away, before
I pick from the candidates. If there are none, write "none".
```

For the first week it put number 3 at the very top, and for the second and third it wrote "none". That "none" is what the addition is really worth. When nothing is said, you can't tell whether there was nothing or it was missed. When it says "none", then on a day you have doubts you can look through the questions yourself (5.4).

### Stop here

All three answers could be used as they were, so the CEO left the instructions alone. They come to a dozen lines or so. Below them in the same document the CEO added a note only they would see, and leaves it out when giving the instructions to the AI.

```markdown
## Notes for me only
- Cases: questions from weeks one, two and three (in this folder)
- Verdict: used all three as they were
- Change 1: delivery days. An idea I'd dropped came up all three times.
- Change 2: people feeling unwell. The model did it by itself, but if it's missed, someone gets hurt.
- Look again: when the delivery contract ends in March
```

One more problem came into view. For the second week, the answer picked up a customer's words, "again", about the leaking soup, but it didn't know what the CEO had fixed the week before. One sentence on "what I fixed last week" would probably solve it. That isn't fixing a sentence that went wrong. It's **carrying something into the next week**, and so it belongs to chapter 8. It won't be too late to start on that when they begin to feel the lack of it.

---

## 10.5 Example two: three people writing in-app notices

Three developers make a booking app for hair salons. This team is made up too. Every time they put out a new version of the app (a release), they announce what changed in an in-app notice, and AI writes the draft. The material is the list of PRs merged this time. A PR is a proposal to change the code in a certain way. These were the instructions.

```markdown
# Rules for writing release notes
- You are a senior technical writer.
- Analyze the list of PRs step by step, and then write.
- Include every change. Leave nothing out.
- Sort them into Features, Fixes and Chores.
- Write in a friendly yet professional tone.
- NEVER, EVER reveal a client's name!!!
```

### The first day: the real lines first

The model did as it was told. It put the news that the cancellation deadline is changing at the very top, and it didn't use any client's name. But the notice also told salon owners that "we upgraded the test runner" and "we fixed a typo in the README". That was the work of "leave nothing out".

This job has a real line. PR titles contain clients' names, as in "requested by Haneul Hair", and other salons see the notice too. So they did two things on the first day. In the instructions, they took out the exclamation marks and wrote down the reason, and what to say when a name seems to be needed. And they built a small check that compares the notice with a list of client names and stops if it finds even one.

```markdown
These are release notes that go out as an in-app notice. Salon owners read
them while getting ready to open, and need to know what to change today.

It went well if:
- Changes that give the owner something to do come first.
- There isn't a word in it that someone who isn't a developer wouldn't know.
- Each line ends with its PR number. We check against those before posting,
  and then take them out.

Don't include client names. Other salons see this notice too. If a name
seems to be needed, write "one salon".
```

They ran this on three releases. The internal work dropped out, and the language got easier. A feature that was already in the app but hadn't been switched on yet was left out of the notice as well. They had thought they might need a sentence saying "leave out features that aren't switched on", but as far as the runs showed, they didn't. So **they didn't add it.** Had they filled in all the instructions on the first day, a few sentences like that would have slipped in.

### A new mistake, made by a good standard

But something nobody had expected turned up in the notice for the first release.

> The deadline for canceling a booking has changed from 24 hours before to 48 hours before. (…) If you want to accept cancellations up to 24 hours before, **please change the cancellation deadline to 24 hours in your settings today.** (#412)

The PR said only that the default was being changed to 48 hours and that this applied to existing salons too. Whether an owner can change it back in the settings wasn't stated anywhere. The notice written with the old instructions hadn't said to change it back, either. Told to put changes that give the owner something to do first, the model **guessed at something to do and filled it in**.

The model was honest about it. Below the notice it had written that it was assuming owners could change this themselves, and asked for that to be checked. But on a busy day, when someone copies just the notice and posts it, the guess becomes a fact. It had happened in one release out of three, but a wrong notice going out to every salon would cause trouble, so they didn't wait for a second time and added this.

```markdown
Don't put anything in the notice that isn't written in the PRs. It gets
posted as it is, and owners will read a guess as fact. Where you would need
to guess, collect it below the notice under "To check".
```

| | Before adding it | After adding it |
| --- | --- | --- |
| First line of the first release | "(…) please change the cancellation deadline to 24 hours in your settings today" | "(…) please check your salon's cancellation deadline and update what you tell customers" |
| Whether it can be changed back | Written in the notice as if it were fact | Asks the team, "Can owners change it back to 24 hours?" |
| Items for the team to check | One or two per release | Four to seven per release |

Please look closely at the last row. **The benefit came once in three, and the cost was paid all three times.** Whether to keep this addition may come out differently from team to team. This team decided that questions to answer were better than a wrong notice. Not because that is the right answer, but because they are the ones who pick up the phone when salon owners call.

If the longer list gets to be too much, look at the material before you touch the instructions. If every PR came with a note on "can salons change this back, and in which menu", there would be less to ask. Sometimes what falls short is the material and not the instructions.

### You only know a tool, too, once you've run it

Was the sentence about client names really doing any work? As a test, they took it out and ran it again. There were still no names in the notice. They kept it anyway. This is a real line: once a name gets out, it can't be undone, and a single test doesn't show a rare mistake. What they rely on is the check, not the sentence.

But in this test, the check stopped for the wrong reason. There were no names in the notice, but in the note to the team below it, the model had written "Names Haneul Hair and Moa Hair: left out, because this notice goes to other salons too". When false alarms are frequent, people switch the check off. So they changed it to check **only the part that goes out**. A team that doesn't write code could paste just the notice into a new document right before posting, and look for the names one by one with Find.

### One thing to add because there are three of them

Compared with working alone, there's one thing more to do. **Write down your verdicts separately, and only then compare them.** From here on, this is a suggestion that hasn't been run.

Say one person wants to use a notice as it is and another says it won't do. Before you argue over who is right, look at the words in the standards for checking. Does "changes that give the owner something to do" mean only the ones where a setting has to be changed, or does it include the ones customers need to be told about? If the meanings split there, that is the first word to agree on the way chapter 7 describes. If you still differ once the meaning is agreed, settle on one person whose standard is final for this notice (3.3).

---

## 10.6 When to widen, when to stop, when to go back

### When it's time to widen, there are signs

Chapters 7 to 9 aren't preparations to make ahead of time. They're chapters to open when a sign appears.

| Sign | What to open | The smallest first step |
| --- | --- | --- |
| Someone else starts using the same instructions | Chapter 7, appendix C | The meaning, and the "not this" line, of one word your verdicts split over |
| Tomorrow you'll go on with the same work | Chapter 8 | Just "Decided" and "Dropped" |
| A second job is about to copy a sentence from these instructions | Chapter 9, appendix D | Put that sentence in one place and point to it |
| It also runs while nobody is watching | 4.4, chapter 6, appendix B | First take away any permission that reaches outside |

Widen without a sign, and all you add is things to look after. Giving a word agreement and an owner to instructions that only you use, now and then, isn't preparation. It's baggage.

### When to stop

- **You've used the result as it is three times in a row.** Leave the instructions alone, even if it feels as if they could get better. This number, too, is this book's suggestion.
- **The mistakes that are left are different every time.** They're closer to chance than to something a sentence could fix. Having a person look through is cheaper.
- **You spend longer fixing the instructions than fixing the results.** The more you fix, the more you lose.

Stopping doesn't mean throwing away the three cases. When the model or the app changes, run them again, and you'll soon see what is different. When you do, look for **sentences to take out** before you think of adding any (6.4). Just leave the real lines in.

### When to go back

| If this happens | Where to go |
| --- | --- |
| A sentence you added has thrown off something that was working | Take it out and go back to the instructions just before. This is why you keep the version from before a change |
| You've added three sentences, and you rewrite as much as before | It may be the purpose that's wrong and not those. Start again from the one sentence of purpose (10.2) |
| You rewrote the purpose, and nothing changed | You picked the wrong job, or the material isn't there, or you haven't decided yet. Go to 10.1 |
| Seeing the results changed your standards for checking | Change them. But write down the reason, and judge the earlier results again by the new standard |

---

## Sorting principles from techniques

What I call a principle here is something I expect to stay when the model changes. It doesn't mean that its effect has been confirmed.

| Content | Kind | Where |
| --- | --- | --- |
| Start short and fill in only what goes wrong | Principle | Main chapters |
| Draw the lines that must not be crossed on the first day, and block what can be blocked | Principle | Main chapters |
| When it's wrong, first ask "could the model have known?" | Principle | Main chapters |
| After a fix, run what was already working again too | Principle | Main chapters |
| Widen when a sign appears | Principle | Main chapters |
| Three cases, a sentence after two mistakes, stop after using it as it is three times | Technique | This chapter. Change the numbers to suit the job |
| How to compare in new conversations, how to turn off an app's memory | Technique | Appendix A.6, A.7 |
| Collecting cases and running them automatically | Tool | Appendix B.7 |

---

## The case against

### Standards only appear once you've seen results

Following chapter 5, this chapter said to write down your standards before you see the result. There is a study that runs straight into this.

A 2024 study had nine practitioners who use AI in their work grade an AI's answers. You need standards to grade, and yet **it was by grading that the standards became clear.** Five of the nine wanted to add a standard after seeing a new kind of bad answer, and they also read standards they had already set in a different way to suit the answers. The researchers call this "criteria drift", and go so far as to say that it's impossible to settle all your criteria before you've seen the outputs.

This objection is right. It was so in the examples, too. "Don't write anything that isn't in the PRs", and the fact that questions from people feeling unwell are a real line, only came about after seeing results. I still say to write them down first, because only when something was written down first **can you see that the standard has changed**. The first standard isn't the right answer. It's a stake in the ground. You may move it, but you should know that you did.

### Three cases won't show you rare mistakes

True. Something that goes badly wrong once in a hundred times will hardly ever show up in three cases. This order is made for fixing **work that goes wrong often, and by a little**. If it's something rare that would hurt a lot, don't try to solve it with more cases. Solve it with a step where a person checks, and with permissions (chapters 4 and 6). And if it's something that runs by itself hundreds of times, the evaluation in appendix B.7 comes first.

### Once models improve, this chapter won't be needed either

If a model hears just the purpose, asks back what it needs, finds what's wrong by itself and even suggests which sentence to fix, the effort in this chapter will shrink a great deal. The examples already showed a little of that. The old instructions did better than expected, one sentence they had meant to add wasn't needed, and the model owned up to its own guess.

Still, there is something in the examples that stayed with people all the way through. They **decided** that Monday delivery had been dropped, and they **decided** that a longer list to check was better than letting a guess out. What stays may not be the order but these decisions. If so, please read this chapter as a way of finding out, with little effort, what is yours to decide.

---

## In short

- Don't fill in everything in the order of the book. **Start short, and fill in only what goes wrong, one sentence at a time.**
- **The lines that must not be crossed are the exception.** Draw them on the first day, and block what can be blocked. And don't delete one because the model kept to it a few times.
- What to have at the end of the first day isn't finished instructions. It's **three cases, the standards for checking, and three verdicts**.
- When it's wrong, first ask "could the model have known?" It may be something you haven't decided yet.
- Even a good standard makes new mistakes. After every fix, run **what was already working** again too.
- Open chapters 7 to 9 **when a sign appears**, and once you've used the result as it is three times, **leave the instructions alone**.

---

## Try it

I've written down only as much as you can do today.

1. Pick one job where you rewrote what AI gave you this week, and answer the four questions in 10.1. If even one answer is "no", pick another job.
2. Paste three past cases of that job into one document. Above them, write two or three standards for checking, and write the lines that must not be crossed. If there are none, write "none". Don't run anything yet.
3. Take the instructions you've been using, just as they are, run them once on each of the three, and write down the verdicts. If you can use all three as they are, this job is done. If not, take the one thing that took you longest to fix, look it up in the table in 10.3, fix just one sentence, and run all three again.

---

## Sources

These are the materials this chapter leans on. On December 24, 2026, the full texts were opened and checked against the passages here. Both studies had few participants and used the models of their time, so look at how people behaved rather than at the numbers.

- Zamfirescu-Pereira et al., Why Johnny Can't Prompt (CHI 2023; ten people who weren't AI experts, improving a chatbot's instructions; the habit of generalizing from one success or failure is in sections 4.1 and 4.2): https://people.eecs.berkeley.edu/~bjoern/papers/zamfirescu-johnny-chi2023.pdf
- Shankar et al., Who Validates the Validators? (April 2024; nine practitioners; criteria drift is in section 7.3.1): https://arxiv.org/abs/2404.12272
- Anthropic, Prompt engineering overview (recommends having success criteria, a way to test and a first draft before you polish your instructions; it points the same way as this chapter's first day): https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- The log of running this chapter's two examples (December 24, 2026; eight sets of instructions, eighteen runs, one Claude model. The log hasn't been put in the repository yet)

There are a few things to know when you read the examples. The companies, the team, the questions and the PRs are all made up. The model's answers are what it really produced, shortened, and translated here from Korean. In both examples the original instructions were run only on the first set of material, and the rest were run just once for each pairing of instructions and material. Run the same thing again, and you may get a different answer. The one that made up the material, the one that ran it and the one that judged the results were all AI. It was run inside a work tool that has other instructions attached, so it may be different in your app.

"Three cases", "a sentence after two mistakes", "stop after using it as it is three times" and the order itself are this book's suggestions. No study was found that measured their effect.

---

**Previous**: [Chapter 9. Context shared across jobs](09-shared-context.md) | **Appendix**: [Appendix A. How to do it in 2026, without code](appendix-a-non-developers-2026.md)
