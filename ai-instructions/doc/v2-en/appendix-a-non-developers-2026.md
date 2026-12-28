<!-- English draft. Made from ../v2/appendix-a-non-developers-2026.md at commit a5623619. Words and voice: terms-and-voice.md -->
# Appendix A. How to do it in 2026, without code

> **As of December 2026.** This appendix is made to go out of date. The main chapters cover what to keep in your instructions. This appendix covers how to do that with the models and apps we have now. When the models change, this is the first part to rewrite.

### In this appendix
- An order for writing instructions, and a one-page template
- Old techniques like "act like an expert" and "step by step", and where they stand now
- Sample sentences for each type of question
- Four limits you run into when working with AI, and where they stand now
- Three sets of instructions from a year ago, rewritten by this book's standards
- Tools for checking: a review sheet, side-by-side comparison, a mistake log
- How to carry a conversation forward: what to put where, and the sentences for handing it over
- Signs that this appendix is out of date

---

## A.1 An order for writing instructions

This template puts the four questions from the main chapters on one page. Just fill it in from the top. In one place the order differs from the chapters: **how to check** comes right after the purpose. As I said in chapter 5, once you've settled what you'd have to see to say it went well, the rest follows.

```markdown
## What this is for (purpose)
[One sentence on what whoever receives the result will do next]

## It went well if (how to check)
- Could I use this as it is, without changing anything?
- [Standard 1]
- [Standard 2]

## The shape of the result (output)
[Who reads it, and where. Give the reason along with any format]

## Material (input)
[The range and source of the material. What isn't in the material. For words whose meanings split, the meaning used this time and the "not this" line]

## If things collide (what matters more)
[A comes before B. The reason is ...]

## Lines that must not be crossed (what must not happen)
[The line, the reason, what to do instead. Where to stop and ask]
```

You don't have to fill in everything. For a request you'll use once and throw away, the first two parts are often enough. The more you reuse the instructions, or share them with others, the further down you should fill it in.

---

## A.2 Where the old techniques stand now

Here is another look, as of December 2026, at techniques that were once widely recommended. "Advice a year ago" is what this book's first manuscript recommended, and "Evidence" is the material checked while writing this appendix. Anthropic, which comes up often, is the company that makes Claude. A model company's official documentation is about its own models, so it may be different with models from other companies.

| Technique | Advice a year ago | Now, in 2026 | Evidence |
| --- | --- | --- | --- |
| **Giving a role** ("like an expert with ten years of experience") | Always put one in | Still useful for setting the tone and the focus. Research hasn't confirmed that it raises accuracy. If accuracy matters, write **whose standards apply** (chapter 3) instead of a role | Anthropic's documentation recommends a one-sentence role. Zheng et al. (2024) and Mollick et al. (December 2025) found no effect on accuracy |
| **Think step by step** (CoT) | The harder the problem, the more you need it | Models with thinking switched on do it without being told. In many cases a general instruction like "think thoroughly before you answer" does better than a handwritten plan of steps | Anthropic's documentation |
| **Writing out the method in steps** | Always put it in | Leave it out unless the order itself matters (a legal procedure, a fixed order of inspection). The model makes its own plan | Anthropic's documentation ("Prefer general instructions over prescriptive steps") |
| **Giving examples** (few-shot) | Put in two or three | Still one of the surest ways to get the format, the tone and the structure right. Put in 3 to 5 that differ from one another, and vary them so they don't share something you never meant | Anthropic's documentation |
| **Emphasis** (capitals, "never", "must") | Make prohibitions unmistakable | Today's models follow instructions well, and heavy emphasis can make them apply an instruction too widely. Write it plainly, and attach **the reason** instead | Anthropic's documentation (recommends softening aggressive language) |
| **Attaching a reason** | Write it if there's room | One of the ways whose effect is confirmed most reliably. "This will be read aloud, so don't use ellipses" does better than "no ellipses" | Anthropic's documentation |
| **Having it check itself** | Tell it to when the job is done | Some of the newest models check themselves without being told, and if you tell them to, they check too much and slow down. It varies by model, so take it out and compare (chapter 6) | Anthropic's documentation |
| **Avoiding vague adjectives** ("enough", "appropriate") | Turn them into numbers | Still holds. But better than numbers is **a standard you can check** (chapter 5) | Chapter 5 of this book |
| **Putting prohibitions at the very top or the very bottom** | Not covered | There is research showing that the longer the instructions, the more the early ones are followed over the later ones. But the better solution is to keep the instructions short | IFScale (2025) |
| **Keeping material and instructions apart** | Not covered | When you attach long material, put the material at the top and the question and instructions at the bottom. Mark off the sections with headings or tags so the two don't mix, and the model gets less confused | Anthropic's documentation (long material at the top, the question at the end; wrap each kind of content in tags) |
| **Having it quote first** | Not covered | With long documents, "first copy out the relevant parts word for word, and then answer" makes it less likely to be pulled toward the wrong part. It also fits "show the evidence" from chapter 5 | Anthropic's documentation |

---

## A.3 Sample sentences for each type of question

Section 2.4 said that what to keep in your instructions depends on what you need right now. Turned into actual sentences, it looks like this. I've split it a little finer, into six types.

| Type | When | Sample sentence |
| --- | --- | --- |
| **Closed** | To check a single fact | "Does this contract have an automatic renewal clause? If it does, just tell me the clause number." |
| **Open** | To gather ideas widely | "Give me 10 ways to lose fewer customers next quarter. Make them go in different directions." |
| **Exploratory** | To get a sense of a field you don't know yet | "Tell me what someone publishing an e-book for the first time is likely to overlook. I'm at the point where I don't even know what to ask." |
| **Comparative** | To choose between two or three | "Compare plan A and plan B on cost, schedule and risk. One line on which is better for each." |
| **Within limits** | To find an answer that fits your conditions | "Give me only what can be done in two weeks on a budget of $1,000." |
| **A question about the question** | When the question itself is hazy | "Don't answer right away. Ask me just three things you'd need for a good answer that I haven't told you yet." |

If you remember only one, make it the last row. It's the most useful sentence there is when what you want is hazy.

---

## A.4 Four limits of working with AI, as they are now

There are four limits people often run into when they work with AI. Within a year, where they stand has changed quite a bit.

| Limit | In 2025 | Now, in 2026 | Where the main chapters cover it |
| --- | --- | --- | --- |
| **How much it can see at once** (context length) | If it's long, it loses the middle | The amount it can hold has grown a lot, but there are still reports that the longer the input, the lower the accuracy, even on simple tasks | Chapter 6, "Weigh what a line does against what it costs", and chapter 8 |
| **Making things up** | It often mixes in plausible falsehoods | Less than before, but not gone. Giving it the material and having it show its sources is still the surest way | Chapter 5, "You can only check what shows its evidence" |
| **Uneven results** | Ask the same thing, get a different answer | Unchanged. Nobody can promise "the same result every time", so change the goal to **a result you can check** | Chapter 5 |
| **Hard to fix** | The more instructions there are, the harder it is to know what to change | This stays, because it's a problem of people and organizations and not of the model | Chapter 1, the five qualities, and 3.2, "Write the order and the reason together" |

The first three change in degree every time the models change. The last one is the same whatever the model.

### Dividing work into small pieces

There is advice to split a big job into pieces like "sort, extract, draft, check". The reason was that a model couldn't handle it all at once. That reason has grown a lot weaker. You can give it most jobs in one go.

There are still cases where splitting is better: **when you need to check a result along the way.** If you want to see whether the sorting was right before the report gets written, split it. The reason has moved from the limits of the model to the need to check (chapter 5).

---

## A.5 Three sets of instructions, rewritten

These are three sets of instructions that this book's first manuscript, a year ago, held up as good examples. Let me rewrite them by today's standards.

### Example 1: summarizing newsletters

**The 2025 version**
```markdown
# Role: professional summarizing assistant
# Goal: summarize the given email in 3 bullet points.
# Output rules
- The summary must consist of 3 bullets (-).
- Each bullet must end as a complete sentence.
- Put the most important conclusion or action item in the first bullet.
```

**The 2026 version**
```markdown
This is a summary I skim on my phone on the way to work, to decide whether to read the email today.

- Keep it to three lines or fewer. It has to fit on one phone screen.
- On the first line, say whether there is anything I have to do today. If there isn't, write "Nothing to do".
- Don't count ads or event announcements as something to do.
```

What changed: the role is gone, and there is **a purpose** (deciding whether to read it). The format rules got a reason, and "the most important" became "something to do today", **a standard you can check**.

### Example 2: marketing copy

**The 2025 version** gave the role of "a senior copywriter with ten years of experience", described the target customers, the tone and the product, and then asked for five lines of copy.

**The 2026 version**
```markdown
We're going to choose a direction at next week's launch meeting. So it matters more that these go in different directions than that they're polished.

- Write five lines of copy, each leading with a different feature.
- They're for people in their 20s and 30s who like to try new technology early. Humor is good, but leave out anything that runs down a competitor.
- For each one, add a line saying which feature it leads with. That's what we'll choose by in the meeting.

[Product information]
```

What changed: the role is gone, and it now shows that this is **work without a right answer** (chapter 5). So "different from each other" comes before polish (chapter 3), and the result carries what they need in order to choose.

### Example 3: pulling action items out of meeting notes

**The 2025 version** gave the role of "a meticulous project manager" and a method in three steps, and asked for the result in JSON, a format programs read. It also had the constraint "if it's unclear, don't guess, leave it null (empty)". This one was well made to begin with. That last constraint in particular got **what to do instead**, from chapter 4, exactly right.

**The 2026 version**
```markdown
This is a list of action items to post in the team chat right after the meeting. People should be able to see their own name and start moving.

- For each item, give the person responsible, what to do, and the deadline.
- If any of the three isn't clear from the meeting notes, don't make it up. Write "needs checking". A blank is better than the wrong person's name.
- Collect separately anything where it isn't clear whether it was a promise, like "I'll look into it". I'll make the call on those.
```

What changed: the role and the steps are gone. If you don't write code, a list people can read is enough in place of JSON, and if it has to go into another program, enforce the format with a tool and not with instructions (appendix B). Instead, there is one more line, **passing the unclear cases to a person** (chapters 3 and 4).

---

## A.6 Tools for checking

### A simple review sheet

Each time you get a result, write down just three lines. With more items than that, you won't keep it up for long.

```markdown
Date:          Version of the instructions:
1. Could I use it as it was? (as is / changed a little / changed a lot / rewrote it)
2. Which standards for checking did it miss?
3. One thing to change in the instructions next time:
```

Number 1 is the "rework rate" from chapter 5. Once you have about ten of these, you can see whether changing the instructions has helped.

### Comparing side by side

To see whether a change to your instructions really made things better, the easiest way is to put the versions from before and after into two chat windows and compare. Do it like this.

- Open two **new conversations** where nothing has been said yet, and put the original instructions in one and the changed ones in the other. If you've switched on a feature that lets the app remember earlier conversations, switch it off or use a temporary chat, so its influence doesn't get mixed in. Whether a temporary chat also leaves out what is already in memory differs from app to app, so see the table in A.7.
- For input, use **the cases collected in your mistake log** just as they are. With new input every time, you can't tell whether the difference comes from the instructions or from the input.
- Change **only one sentence** at a time (chapter 5).

### A mistake log

For the mistake log from chapter 5, this much is enough. Write down one or two cases that came out well in the same form, too. You'll use them to see whether those still work after you've changed the instructions.

```markdown
## [Date] [What job]
- What I gave it: [the original input, or a file name]
- What I expected:
- What I got:
- The sentence I changed in the instructions:
- Did I run it again after the change? yes / no
```

---

## A.7 How to carry a conversation forward

This is how to use the **running record** from chapter 8 in today's apps. A running record is a short document that says in four parts what was decided, what was dropped, what is still open, and where things stand. The app features were checked on December 23, 2026, in the official help pages for Claude, ChatGPT and Gemini. The table and notes right below are about Claude, and where the names or the behavior differ among the three apps, that is written separately under "Where the apps differ".

### What to put where

| Place | Good to put here | Watch out for |
| --- | --- | --- |
| **The conversation** | The one judgment you're working on now | When it gets long, the early part may be replaced by a summary |
| **A project** (a place that keeps material and instructions together) | The running record, material you'll look at many times. Lines that must not be crossed go in the project's instructions field | If you don't take out old files, they keep getting read along with the rest |
| **The memory feature** | Things about you that don't change for a long time (what you do, formats you like) | Don't put decisions about your work here. It's hard to see which is the latest |
| **Your own document** | The original of what was decided, and what colleagues will look at too | It stays even if you change apps. Important decisions go here |

There are three things to know about the memory feature. In Claude, you can open memory in the settings to read and edit it, and **deleting a conversation doesn't delete the memories that came from it.** If there's something you don't want kept, talk about it in a conversation that isn't recorded (an incognito chat).

### Where the apps differ

The same feature has different names in different apps, and what happens when you delete something differs too. The menu names are as written in the English help pages, so they may look different if your app is in another language.

| | Claude | ChatGPT | Gemini |
| --- | --- | --- | --- |
| **A place that keeps material and instructions together** | Projects | Projects | Notebooks (being rolled out in stages) |
| **Where to see and correct memory** | Settings > Your Claude | Settings > Personalization > Memory | Turn it on and off under Settings > Personal Intelligence. Correct what's wrong in a conversation |
| **If you delete a conversation, its memories** | Stay. Delete them separately from memory | Memories that were saved separately stay. Delete both the memory and the conversation | Are deleted once you delete every conversation that contains them. It takes a little while to take effect |
| **A conversation that leaves no record** | Incognito chat | Temporary chat | Temporary chat |
| **Memory inside a project** | Each project has its own. You can turn off sharing your account memory with it | You can choose memory for that project only. Shared projects always work that way | Couldn't be confirmed |

When you want an answer without the influence of memory (the side-by-side comparison in A.6), there is one thing to watch out for. ChatGPT's temporary chat doesn't create new memories, but unless you choose otherwise, **it does use the ones you already have.** Choose Unpersonalized when you start. In Claude, when you start a new conversation, you can turn memory off for just that conversation from the + menu.

### When to move to a new conversation

In the three cases from 8.4, move, however long or short the conversation is: when what you're judging has changed, when you've corrected it and it gets the same thing wrong again, and when you're reviewing something you made.

I haven't given a number of turns after which to move, because it depends on the app and the model. Instead, when a conversation starts to feel long, ask, "Please list everything we've decided so far." If something decided earlier is missing, or something old is mixed in, it's time to move.

### Four sentences to use as they are

**When you finish a conversation**
> Please write a record for carrying this conversation forward. Use four parts: what was decided (with the reason and the date), what was dropped (with the reason), what is still open, and where things stand. If it isn't clear whether something was decided or only floated, don't put it under "Decided". Collect it separately.

**When you start a new conversation**
> Please read the record below, and before you start work, tell me briefly what has been decided, what hasn't, and what there is to do next. Start once I say that's right.

**When a decision has changed**
> The threshold for free delivery has changed. Please correct that entry in the record, and move the old threshold, with the reason, to "Dropped". Don't touch the other entries.

**When you clear out old material**
> Please find where the files in this project contradict each other, and show me in a table. Don't choose which side is right. If there are dates, include them.

### When you do several jobs on your own

If you use the same decision in several conversations (chapter 9), keep one short document with only the decisions, and **connect that document** to each conversation or project. If you copy and paste, the old version stays behind even after you correct the original. If your app can't connect documents, note at the bottom of the document where you pasted it, and correct those together when it changes.

---

## A.8 Signs that this appendix is out of date

When you see any of these, it's time to rewrite this appendix.

- Your own results keep coming out different from the "Now, in 2026" column in A.2
- The official documentation for the model you use recommends the opposite of A.2
- Apps start taking care of standards for checking, showing evidence and stopping to ask by themselves, without instructions
- You do the last exercise in chapter 6 again after a year, and more than half of the sentences have moved to the "model" box

---

## Sources

These are the materials this appendix leans on. Anthropic's documentation was checked again on December 23, 2026. The rest was checked on December 12.

- Anthropic, Prompting best practices: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Zheng et al., on the effect of personas in system prompts (EMNLP Findings 2024): https://aclanthology.org/2024.findings-emnlp.888/
- Basil, Mollick et al., Prompting Science Report 4 (December 2025): https://arxiv.org/pdf/2512.05858
- IFScale, on the number of instructions and how many are followed (2025): https://arxiv.org/abs/2507.11538
- Chroma, Context Rot (July 2025): https://www.trychroma.com/research/context-rot

A.7 was checked on December 23, 2026, against the documents below.

- Claude Help Center, memory and searching past conversations: https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context
- Claude Help Center, usage and length limits (automatic summaries of long conversations, projects): https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work
- OpenAI Help Center, Memory in ChatGPT: https://help.openai.com/en/articles/8590148-memory-in-chatgpt
- OpenAI Help Center, Projects in ChatGPT: https://help.openai.com/en/articles/10169521-projects-in-chatgpt
- Gemini Apps Help, memory of past conversations: https://support.google.com/gemini/answer/16598469
- Gemini Apps Help, Use Gemini Apps (temporary chat): https://support.google.com/gemini/answer/13275745
- Gemini Apps Help, notebooks: https://support.google.com/gemini/answer/16972047

---

**Previous**: [Chapter 9. Context shared across jobs](09-shared-context.md) | **Next**: [Appendix B. How to do it in 2026, as a developer](appendix-b-developers-2026.md)
