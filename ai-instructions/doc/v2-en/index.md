<!--
English draft. Made from ../v2/index.md at commit c5d758c7.
For whoever edits this file, human or AI:
- Korean in ../v2/ is the original. Don't change the Korean from here.
- The first line of every chapter file names the Korean commit it was made from. To bring a chapter up to date, read `git diff <that commit> origin/main -- ai-instructions/doc/v2/<file>`, apply the change, and update the line.
- Settle words in terms-and-voice.md first, then use them in the chapters.
- When a chapter is added or a heading changes, update the contents below in the same commit.
-->
# A Guidebook to AI Instructions: What Stays When the Model Changes

> **This is a draft.** Only the preface and chapters 1 to 6 are in English so far. Chapters 7 to 9 and the appendixes are in Korean, and so is the original.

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

#### Not in English yet (links go to the Korean)
- [Chapter 7. Same word, same meaning](../v2/07-same-word-same-meaning.md)
- [Chapter 8. Context, what is in front of the model](../v2/08-context-in-front.md)
- [Chapter 9. Context shared across jobs](../v2/09-shared-context.md)

### Appendixes (Korean only for now)

- [Appendix A. How to do it in 2026, without code](../v2/appendix-a-non-developers-2026.md)
- [Appendix B. How to do it in 2026, as a developer](../v2/appendix-b-developers-2026.md)
- [Appendix C. Instructions shared by several people](../v2/appendix-c-shared-instructions.md)
- [Appendix D. Looking after an organization's context](../v2/appendix-d-organization-context.md)

---

## Where to start

Chapters 7 to 9 and the appendixes are in Korean for now.

| You are | Suggested order |
| --- | --- |
| Reading this for the first time | Preface, chapter 1, chapters 2 to 5, then 6, 7, 8 and 9, then the appendix that fits you |
| Looking for something to use right away | Preface, chapter 1, appendix A or B. When you get stuck, back to the main chapters |
| Sending instructions out to several places (a team, or several AIs) | Preface, chapters 1, 3 and 7, appendix C (developers, on to appendix B.5) |
| Carrying long work forward with AI | Preface, chapters 1 and 8, appendix A.7 or B.10 |
| Sharing the same decisions across several jobs or teams | Preface, chapters 1, 8 and 9, appendix D |
