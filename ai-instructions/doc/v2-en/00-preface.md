<!-- English draft. Made from ../v2/00-preface.md at commit c5d758c7. Words and voice: terms-and-voice.md -->
# Preface: What stays when the model changes

> **This is a draft of the English edition.** All the chapters and appendixes are in English now, but none of it is final. The [contents page](index.md) links to the Korean original.

A little over a year after I finished the first manuscript of this book, I read it again. A good part of it had already gone stale.

"Tell the AI to think step by step." "Give it an expert role." "Put in two or three examples." Advice like that. It wasn't wrong. It really did help the AI of the time. But today's AI thinks in steps without being told, and finds the right tone without being handed a role. When you write down something the AI already does by itself, your instructions get longer and nothing else changes.

Other parts hadn't aged at all. They were questions. Who is going to read this report? When speed and accuracy pull apart, which one wins? What would the result have to look like for us to call it good? However smart AI gets, it can't settle these for you. The answers rest on **your judgment**, not on its ability.

So I put the parts that hadn't aged at the center and wrote the book again from the beginning. You don't need to know the first manuscript. This book is enough.

---

## What this book claims

The book starts from a single claim. Before that, let's agree on a few words.

- **The model** is the AI that reads what you write and answers, inside a chat app or a tool you use at work.
- **Instructions** are what you write for the model when you give it a job. One line typed into a chat and forgotten is a set of instructions. So is a long text you save and use again and again. People often call them prompts.
- **A tool**, when I say "enforce with a tool", is anything that blocks or checks without having to be asked. Sharing permissions, document templates and spreadsheet formulas all count.

Here is the claim.

> **Keep in your instructions only the standards the model can't set for you. Enforce the rest with tools, or leave it to the model.**

By standards I mean the ones you judge by.

Every sentence you could write in a set of instructions ends up in one of three boxes.

```mermaid
flowchart LR
    S[A sentence in your instructions] --> J[Keep it in the instructions]
    S --> T[Enforce it with a tool]
    S --> M[Leave it to the model]
    J --- J1[Standards that are yours to set]
    T --- T1[Rules that must hold, and that a machine can block or check]
    M --- M1[Things the model already does well]
```

- **Keep in the instructions** what you have to decide and the model can't decide for you. What you want, what matters more, what must not happen, how to check.
- **Enforce with a tool** the rules that must hold and that a machine can block or check. File formats, approval before something is sent, files that must not be deleted. A setting or an automatic check is surer than a sentence that asks nicely. Many such tools need no code at all (chapter 6).
- **Leave to the model** what today's models already do well: polishing sentences, working out an order to think in, choosing a tone.

Chapter 6 goes into how to draw these boundaries. To draw them, you first need to know what your standards are.

---

## Techniques and principles

The advice in this book comes in two kinds.

- **Principles** stay when the model changes. They are what people and organizations have always needed when one person gives work to another. They are in the main chapters.
- **Techniques** are ways of doing it that work well with the models and tools we have now. They are very useful, and they expire. So they are in the appendixes, with a date on them.

One question tells them apart. You can put the same question to any sentence in your own instructions.

> **"If the model were twice as smart and could look up everything I have, would it still need this sentence?"**

Try it on a sentence from a set of instructions. If the model would still need it, the sentence carries **a decision of yours**. "The CFO is going to read this report, so start with costs" does. What comes first is yours to decide.

The sentences it wouldn't need fall into two groups, depending on why.

- **Sentences a smarter model wouldn't need** are techniques. "Think step by step" is one.
- **Sentences a model wouldn't need if it could look things up** are information. "Our fiscal year starts in April" is one. As long as the model can't see where that is written, you have to tell it. Once it can, you can delete the line. But suppose each department has written down a different meaning for "customer". Which meaning to use this time is not information. It's a decision.

So the sentences in a set of instructions sort into three: **decisions, techniques and information**. What stays when the model changes is the decisions, and the ways of keeping those decisions properly in your instructions are what this book calls principles.

"Could look up everything" doesn't mean you should show the model everything. What you have on file includes decisions that have since changed, and ideas somebody floated and never settled. Writing down what was decided, and what has changed, is also your part. A decision you'll use once goes straight into the instructions. One you'll use again and again goes into a document, and the instructions point to it. Chapters 8 and 9 are about that.

This sorting is itself a hypothesis, of course. Some of what I call principles today may turn out, in a few years, to have been techniques. So rather than ask you to memorize a list of principles, this book tries to leave you with **a question you can use to sort them yourself**.

---

## Who is this book for?

I wrote with two readers in mind.

- **People who work with AI without writing code.** Planners, marketers, writers, team leads: people who give AI jobs in a chat window or inside the tools they use at work.
- **Developers who wire AI together with tools and code.** People who write instructions for agents (AI that carries out many steps of a job by itself), automations and coding tools, and who hold their behavior in place with permissions and tests.

The main chapters are for both. You need standards whether or not you write code. How you put them into practice differs, so the appendixes are split.

---

## How the book is laid out

| Part | What it covers | For |
| --- | --- | --- |
| Chapter 1. What instructions do | Seeing instructions as a way to pass on your standards | Everyone |
| Chapter 2. What you want | Purpose, output, input, and how to find out what you want when you don't know | Everyone |
| Chapter 3. What matters more | Values and their order, whose standards apply, what to do when values collide | Everyone |
| Chapter 4. What must not happen | Lines whose crossing can't be undone, points to stop and ask, what instructions alone can't protect | Everyone |
| Chapter 5. How to check | Standards for checking, who checks, how to improve from a record | Everyone |
| Chapter 6. Instruct, enforce, or leave it? | Putting this preface's claim to work | Everyone |
| Chapter 7. Same word, same meaning | Making sure the words in your instructions mean the same to whoever reads them | Everyone |
| Chapter 8. Context, what is in front of the model | Building up, focusing and carrying forward what gets read along with your instructions | Everyone |
| Chapter 9. Context shared across jobs | How different kinds of work, and organizations, can use the same decisions | Everyone |
| Appendix A | How to do it today without code (dated) | People who don't code |
| Appendix B | How to do it today as a developer (dated) | Developers |
| Appendix C | Instructions shared by several people: seven steps to follow from start to finish | People whose instructions go out to several places |
| Appendix D | Looking after an organization's context: managing decisions that many jobs share | People responsible for a team or an organization |

Chapters 2 to 5 take the four questions that belong in your instructions, one at a time.

1. What do you **want**?
2. What **matters more**?
3. What **must not happen**?
4. How do you **check** that it went well?

If you can answer these four, you already have the skeleton of your instructions, whichever model you use.

---

## How to read it

- **If this is your first time**, read the main chapters in order from chapter 1. Chapter 6 only works once you know the four questions, and chapter 7 is for when you share your instructions with someone else, or with yourself three months from now. Chapters 8 and 9 are for work that doesn't end with one set of instructions, and for jobs that are tangled up with each other.
- **If you need something you can use right away**, read chapter 1 and skip to the appendix that fits you. When you get stuck, come back to the main chapters.
- **If you carry long work forward with AI**, read chapters 1 and 8, then go to appendix A.7 (B.10 if you're a developer).
- **If your instructions go out to several places** (you work in a team, or you use several AIs), read chapters 1, 3 and 7, then go to appendix C. If several jobs lean on the same decisions, read chapters 8 and 9 and appendix D as well.
- **When you read an appendix**, look at the date. If something in it is no longer needed with the model you use, the book isn't wrong. The technique has reached the end of its life.

---

**Next**: [Chapter 1. What instructions do](01-what-instructions-do.md)
