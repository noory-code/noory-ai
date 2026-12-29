<!--
English draft. Made from ../v2/index.md at commit a5623619.
For whoever edits this file, human or AI:
- Korean in ../v2/ is the original. Don't change the Korean from here.
- The first line of every chapter file names the Korean commit it was made from. To bring a chapter up to date, read `git diff <that commit> origin/main -- ai-instructions/doc/v2/<file>`, apply the change, and update the line.
- Settle words in terms-and-voice.md first, then use them in the chapters.
- When a chapter is added or a heading changes, update the contents below in the same commit.
-->
# A Guidebook to AI Instructions: What Stays When the Model Changes

> **This is a draft.** All ten chapters and four appendixes are in English now, but none of it is final. The original is in Korean.

- **Edition**: English draft of the new edition (December 2026). The [Korean edition](../v2/index.md) is the original and is still being revised.
- **For**: people who use AI without writing code, and developers who run agents themselves. The main chapters are for both. The appendixes are split by reader.
- **Words**: [Terms and voice](terms-and-voice.md) lists the English chosen for the words the argument stands on, with the reasons.

> This guidebook was written by a person and an AI together.

## What this book claims

> **Keep in your instructions only the standards the model can't set for you. Enforce the rest with tools, or leave it to the model.**

The main chapters sort those standards into four questions. What do you **want**? What **matters more**? What **must not happen**? How do you **check** that it went well? Chapter 7 is about whether the words in your answers mean the same thing to everyone. Chapters 8 and 9 are about keeping those answers alive in the next conversation and in other jobs.

---

## Contents

### [Preface: What stays when the model changes](00-preface.md)
- What this book claims
- Techniques and principles
- Who is this book for?
- How the book is laid out
- How to read it

### Main chapters

#### [Chapter 1. What instructions do](01-what-instructions-do.md)
- To begin: giving work to a capable new hire
- 1.1 Instructions pass on the standards you judge by
- 1.2 Five qualities of good instructions
- 1.3 Sorting sentence by sentence

#### [Chapter 2. What you want](02-what-you-want.md)
- To begin: what's missing from "summarize this"
- 2.1 Purpose: what are you going to do with this?
- 2.2 Output: the shape depends on who receives it
- 2.3 Input: what to use, and what not to
- 2.4 When you don't know what you want yet

#### [Chapter 3. What matters more](03-what-matters-more.md)
- To begin: two drafts, both fine
- 3.1 What matters more only shows at a fork
- 3.2 Write the order and the reason together
- 3.3 By whose standards?
- 3.4 Decide ahead of time what happens when values collide

#### [Chapter 4. What must not happen](04-what-not-to-do.md)
- To begin: the one sentence a new hire could never guess
- 4.1 The list of prohibitions and the real lines
- 4.2 What to write along with a line
- 4.3 Where to stop and ask
- 4.4 Lines that instructions alone can't protect

#### [Chapter 5. How to check](05-how-to-check.md)
- To begin: can you answer "did it go well?"
- 5.1 A standard for checking is what makes instructions clear
- 5.2 Who checks?
- 5.3 Improve from a record, not from a feeling
- 5.4 You can only check what shows its evidence

#### [Chapter 6. Instruct, enforce, or leave it?](06-instruct-enforce-or-leave.md)
- To begin: the reason, not the fix
- 6.1 Where does this sentence go?
- 6.2 What "a tool" means if you don't write code
- 6.3 Weigh what a line does against what it costs
- 6.4 The boundaries move
- Putting it on one page

#### [Chapter 7. Same word, same meaning](07-same-word-same-meaning.md)
- To begin: who are those 120 people?
- 7.1 We know things by shortening them
- 7.2 Settling a meaning is a decision, not information
- 7.3 Words to agree on, and words to leave alone
- 7.4 Three ways to name things
- 7.5 We agree on words so that we can argue properly
- 7.6 Check where words cross over, and open them up again

#### [Chapter 8. Context, what is in front of the model](08-context-in-front.md)
- To begin: but I told you
- 8.1 Context is everything in front of the model at the moment it answers
- 8.2 If it's written down, the model finds it. If it's nowhere, the model guesses
- 8.3 Building up: keep the judgments, not the conversation
- 8.4 Focusing: lay out what this judgment hangs on
- 8.5 Carrying forward: so that someone seeing it for the first time can take over

#### [Chapter 9. Context shared across jobs](09-shared-context.md)
- To begin: which one is it?
- 9.1 Keep together only what has to change together
- 9.2 Keep one decision, and lay it out differently for each job
- 9.3 Send the gaps back
- 9.4 The owner comes before the storage
- 9.5 When what comes from above collides with what is close by

#### [Chapter 10. Where to start](10-where-to-start.md)
- To begin: you've read it all, and the first sentence won't come
- 10.1 Pick one job
- 10.2 The first day: five steps
- 10.3 From the next day on: how it's wrong decides the next sentence
- 10.4 Example one: alone, sorting questions on a Monday morning
- 10.5 Example two: three people writing in-app notices
- 10.6 When to widen, when to stop, when to go back

### Appendixes

Appendixes A and B have a date on them. They lean on today's models and tools, so when the models change, they're the first to be rewritten. Appendixes C and D have no date, because their methods don't lean on a particular tool.

#### [Appendix A. How to do it in 2026, without code](appendix-a-non-developers-2026.md) (as of December 2026)
- A.1 An order for writing instructions
- A.2 Where the old techniques stand now
- A.3 Sample sentences for each type of question
- A.4 Four limits of working with AI, as they are now
- A.5 Three sets of instructions, rewritten
- A.6 Tools for checking
- A.7 How to carry a conversation forward
- A.8 Signs that this appendix is out of date

#### [Appendix B. How to do it in 2026, as a developer](appendix-b-developers-2026.md) (as of December 2026)
- B.1 Keep instructions short, and let tools enforce
- B.2 Four design principles, for human reasons
- B.3 Control in proportion to risk
- B.4 Workflow patterns
- B.5 State in files: a way of working
- B.6 Agent design
- B.7 Automating evaluation
- B.8 Performance: quality, cost, latency
- B.9 Write instruction files for people
- B.10 The levers for managing context
- B.11 Signs that this appendix is out of date

#### [Appendix C. Instructions shared by several people](appendix-c-shared-instructions.md)
- C.0 When you need this appendix
- C.1 Shared words
- C.2 The order you think in: the thinking sequence
- C.3 Who holds the judgment?
- C.4 Doing it from start to finish
- C.5 The whole map: six layers
- C.6 What moves and what stays
- C.7 A record of one trial

#### [Appendix D. Looking after an organization's context](appendix-d-organization-context.md)
- D.0 How it differs from appendix C
- D.1 A short form
- D.2 Doing it from start to finish
- D.3 When it changes, when there's a gap, when it goes stale
- D.4 Which layer to put it in
- D.5 Is it going well?

---

## Where to start

| You are | Suggested order |
| --- | --- |
| Reading this for the first time | Preface, chapter 1, chapters 2 to 5, then 6, 7, 8 and 9, then the appendix that fits you |
| Wanting to try it on the work in front of you today | Preface, chapter 1, chapter 10. Only where you get stuck, the chapter that covers it |
| Looking for something to use right away | Preface, chapter 1, appendix A or B. When you get stuck, back to the main chapters |
| Sending instructions out to several places (a team, or several AIs) | Preface, chapters 1, 3 and 7, appendix C (developers, on to appendix B.5) |
| Carrying long work forward with AI | Preface, chapters 1 and 8, appendix A.7 or B.10 |
| Sharing the same decisions across several jobs or teams | Preface, chapters 1, 8 and 9, appendix D |
