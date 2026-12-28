<!-- English draft. Made from ../v2/appendix-b-developers-2026.md at commit a5623619. Words and voice: terms-and-voice.md -->
# Appendix B. How to do it in 2026, as a developer

> **As of December 2026.** Like appendix A, this appendix is made to go out of date. It's for developers who run agents themselves, and it covers how to put the principles of the main chapters into today's tools. Model names and prices are all in a single table in B.8. If you don't write code, you can skip this appendix.

### In this appendix
- Short instructions and enforcement by tools: what to move where
- Another look at SSOT, SoC, MECE and atomicity, from the human side
- How to set the strength of control by risk
- Workflow patterns and agent design
- A way of working that keeps state in files
- Automating evaluation
- Performance: quality, cost, latency (with a table of 2026 models)
- Why instruction files should be written for people and not for AI
- The levers for managing context: summaries, handover files, decisions shared by several repositories

---

## B.1 Keep instructions short, and let tools enforce

### The root instruction file is a map

Root instruction files like AGENTS.md and CLAUDE.md are files an agent reads every time. Because they're read every time, it's tempting to fill in every gap. But today's evidence points the other way.

- The Claude Code documentation recommends keeping CLAUDE.md under 200 lines per file, and says that the longer it gets, the less it is followed.
- OpenAI's article on harness engineering says that AGENTS.md should be a "map" of about 100 lines and not "a 1,000-page instruction manual".
- There is also a study in which instruction files kept in a repository didn't clearly raise the success rate and only added cost (Gloaguen et al., 2026). In that study, though, the length of the file had no clear effect on the results. What it supports is less "keep it short" than "don't repeat what is already in the repository". The numbers are in B.10.

So in the root file, keep only what was left in the "instructions box" of chapter 6. The purpose of this project, what matters more, the lines that must not be crossed, how to check that something is finished. Have everything else loaded when it's needed. Guidance that only certain jobs need goes into a skill or a sub-document, for example, and the root keeps just one line saying "for this kind of job, see that document".

### Instructions are context, tools enforce

The Claude Code documentation says outright that CLAUDE.md is "context, not enforced configuration", and tells you to use hooks to enforce rules that must hold. Put into a development environment, the principles of chapters 4 and 6 look like this.

| What you want to protect | With instructions alone | With a tool |
| --- | --- | --- |
| Don't touch anything outside a certain directory | It strays outside now and then | Limit the writable paths in the permission settings |
| Don't run this command | It gets around it under another name | Run it in a sandbox, and don't give it credentials that could do the job. Hooks and deny lists are backup |
| An agent that answers customers must not see internal documents | What it read gets mixed into the answer | Don't give that agent's account permission to read them |
| Don't delete files | It deletes them (see the example just below) | Limit write permission, make it recoverable with git |
| Output in this JSON format | Mostly right | Structured output, tools that enforce a schema |
| It isn't done until the tests pass | It says "the tests passed" | A hook or CI that actually runs the tests |
| Commit message format | Mostly right | Commit hooks, linters |

If hooks and deny lists look only at the name of a command, there is still a way to do the same thing under another name. For something you really have to block, take away **the ability to do it**, not the name.

Even when you move a rule to a tool, keep **one line with the reason in the instructions** (6.1). If it's a tool that checks afterward, like a test or a linter, keep the standard it checks against as well, so that the agent works to it from the start. An agent that knows "this folder holds build output, so anything you edit by hand gets overwritten in the next build" will be careful with other folders of the same kind, too.

### Example: there was a rule, but it was git that saved us

This book was also written together with agents. The instruction file had a rule: "move files to be deleted to `.trash/`". Even so, the repository still has several commits that restore chapters an AI deleted by mistake. What brought them back wasn't the rule. It was git. This example sums up the whole of B.1.

---

## B.2 Four design principles, for human reasons

SSOT, SoC, MECE and atomicity are principles people often bring up when designing instructions for agents. You can explain them as devices that cover the AI's weaknesses: SSOT prevents making things up, atomicity gets around the limits of context, and so on. But these principles were there before AI, and if you move the reasons for them over to people and organizations, they stay whatever the model.

| Principle | The reason that fades (AI's side) | The reason that stays (people's side) |
| --- | --- | --- |
| **SSOT** (single source of truth) | Prevents making things up | When the same rule is in three files, a person corrects one and forgets the rest |
| **SoC** (separation of concerns) | Long instructions get missed | So that you can change one part without touching the others |
| **MECE** (nothing missing, nothing overlapping) | AI follows better when there is structure | So that people can easily find where rules collide or leave a gap |
| **Atomicity** (units that can't be split further) | The limits of context | So that a person can point to the step that went wrong, and undo one step at a time |

The last row is important. Today's models do quite well with a big job in one go. We still divide the work, not because the model can't do it, but **so that people can check it and undo it** (chapter 5).

### Not only rules but meanings, too, in one place

It's easy to apply SSOT only to rules and values, but **the meanings of words** need it just as much (chapter 7). Collect only the words whose meanings split in one short glossary, and put just one line in the root instruction file: "for what these words mean, follow that document".

An experiment published in April 2026 gave three models about 100 questions on sales data and compared the results with and without a 4KB document describing what the metrics mean and the conventions behind them. With the document, accuracy went up by 17 to 23 percentage points (Rumiantsau, Fokeev, 2026). But it used only one kind of data, and it comes from people at a company that sells this kind of semantic layer as a product. Compare for yourself with a few of your own questions, and then decide.

---

## B.3 Control in proportion to risk

You don't have to control everything equally tightly. So what should set the strength? Dividing by how many agents you use is already out of date. Today's agents create subagents by themselves, so "how many do you use" is no longer something people set.

Instead, raise control **in proportion to risk**. Divided along two axes, whether it can be undone and who it reaches, it looks like this.

| | Work only I use | Instructions a team shares | Work that reaches outside |
| --- | --- | --- | --- |
| **Can be undone** | Short instructions are enough | One root file, rules that keep their reasons | A person looks at the result and sends it out |
| **Hard to undo** | A confirmation step before it runs | Limited permissions and tests | Limited permissions, tests, a person's approval |
| **Can't be undone** | Blocked by permissions | Blocked by permissions, approval required | The agent only prepares, a person carries it out |

"Can it be undone?" is the question from chapter 4, and "who does it reach?" is the question from chapters 3 and 4. Even if the cells of the table change, those two questions stay.

For a scheduled job that runs by itself, there is nobody to give "a person's approval". When it reaches a step that needs approval, have it not carry the step out, leave a file saying what needs to be decided, and end (4.3). The next run first checks whether an answer has been written there, and goes on from that.

---

## B.4 Workflow patterns

There are patterns people often use to string together work with several steps. The **pipeline** runs steps one after another, **generate and verify** separates the side that makes from the side that reviews, and **routing** sends requests to different handlers by type. Anthropic's "Building effective agents" (December 2024) lays out nearly the same patterns, and they still hold. Here I'll write only what has changed in 2026.

- **The default is one agent.** Setups where several agents write to the same result at the same time still tend to fail. There is a report that what works is "one that makes, plus a reviewer who looks with a clean context" (Cognition, April 2026). That means the generate-and-verify pattern holds, with one condition attached: "writes stay single-threaded".
- **Give the reviewer a new context.** Have a model review its own result in the same conversation, and it grades with the same judgment (5.2). Give the review to a separate session, or a separate agent, that doesn't know how the thing was made.
- **Model companies do routing too.** You don't necessarily have to build your own router to hand out requests. Some model providers offer, at the API level, a feature that passes a request on to another model when the first one refuses it. The Claude API has a feature in beta that resends a refused request to another model and returns it as a single response (server-side fallback, checked on December 23, 2026). Check before you build your own.
- **Don't create a specification format such as workflow.yaml.** There are times when you'll want to define workflows in a YAML format of your own. Today a short piece of code or a feature of your agent tool is often enough, and a format of your own only adds documents to review.

---

## B.5 State in files: a way of working

In long work that runs over many sessions, a newly started agent has to be able to tell how far things have come. When this book was being written, the work was split into five levels, Quarter, Phase, Sprint, Story and Task, and the current position was recorded in a file called `PROGRESS.md`. Commits were tied to this tree of plans, too. The template is in this repository's [project-template](../../project-template).

The core of this structure is nearly the same as the one Anthropic published for long-running agents at the end of November 2025. It's a cycle: read the progress file, do just one unit, test, commit, update the progress file. After using it, what to keep and what to cut became clear.

| What to keep | What to cut |
| --- | --- |
| State lives in a file outside the model | Five levels. Two or three are enough in many cases |
| Do only one unit at a time | Rules on sprint size (7 stories or fewer). We broke this ourselves, with 15 |
| When a unit is done, commit and update the progress file | Putting level numbers in commit messages. Unless a tool enforces it, leave it out |
| A person can read the progress file at any time and know where things are | |

I'd add two things.

- **The format of the progress file.** Anthropic explained that it kept its feature list in JSON because the model is less likely to overwrite JSON by mistake than Markdown. One option is to split them: Markdown for files people read often, JSON for checklists the agent updates.
- **Criticism of spec-driven development.** Some argue that the deeper the levels and the more documents there are, the more you end up making documents even for small jobs, and the more there is to review (Böckeler, October 2025). A single small bug ends up with four user stories. Match the weight of your way of working to the size of the job.

---

## B.6 Agent design

There are times when you'll want to divide agents by role, such as planning, reasoning, experimenting and reflecting. Before you do, look first at what practice in 2026 has confirmed.

- **Subagents are a tool for dividing context.** Give research with a lot to read to a subagent, and the main agent's context doesn't get cluttered with things it will never look at again. This reason weighs more than dividing up roles.
- **Multi-agent setups are expensive.** Anthropic reported that its multi-agent research system gave much better results than a single agent, but used about 15 times the tokens of a chat, and that it didn't suit work with strong dependencies (June 2025).
- **Tools are a budget too.** Tool definitions also take up context. An agent doesn't become more capable the more tools you give it. It's better to have it load the tools it needs when it needs them.
- **Don't trust self-evaluation.** Anthropic's article on long-running agents (March 2026) says that self-evaluation can't be relied on, so have a separately tuned evaluator. When this book's first manuscript was given to an AI to review its own work, it said "96.3 points, ready to publish", while in fact not even the table of contents matched the files.

The place that ties several agents together and coordinates them can also be held by a person instead of an agent. Appendix C.3 covers that idea.

---

## B.7 Automating evaluation

Put the mistake log from chapter 5 into a development environment, and it becomes a regression evaluation set. The order recommended in Anthropic's article on agent evals (January 2026) goes like this.

1. **Start from real failures.** A set of 20 to 50 tasks that really went wrong is better than tests you made up.
2. **Mix your graders.** Code for what code can tell apart, a model grader (having another model do the grading) for what needs judgment, and a person for what is still unclear. Even when a model does the grading, **people set the standards** (5.2). Take samples and check whether they match a person's grading.
3. **Read the logs before the scores.** If the score went up and you don't know why, the grader may be measuring the wrong thing (the case against, in chapter 5).

Evaluation isn't an advanced feature to add once the agent is finished. Settle it before you start building. That is also why this book put "how to check" among the four questions of the main chapters.

---

## B.8 Performance: quality, cost, latency

**Quality, cost and latency trade off against one another.** Raise one, and you give up some of another, so optimizing performance means choosing the balance that suits the job. This idea stays when the model changes. What changes is the levers you use to set that balance.

### The levers, biggest effect first

1. **Caching.** If you send the same opening part again and again (a system prompt, a long document), prompt caching can cut the cost and latency of that part a great deal. Quality stays the same.
2. **Batch what isn't urgent.** Large jobs whose results you don't need right away are cheaper through the batch API.
3. **Adjusting the effort level on the same model.** Today's models have a setting for how deeply to think. Before you design a cascade (a small model first, a bigger one if that fails), try **the best model at a low effort level**. If that's enough, you're done with one model, and your cache isn't split either.
4. **Choosing the tier that suits the task.** Send work that is high in volume and has to be fast, like classification, extraction and routing, to a small tier, and long agent work or hard reasoning to a large one.
5. **Independent work in parallel.** Run things that don't need to wait for each other at the same time, and the total time goes down. Agents now sometimes make tool calls that don't depend on each other at the same time, on their own.

Measure cost per **finished task**, not per request. If a cheap model needs three retries to finish, it isn't cheap.

### Model tiers in December 2026 (Anthropic)

The table below was checked on December 23, 2026, in Anthropic's official model and pricing documentation. When Opus 5.6 and Sonnet 5.6 came out on December 21, the models in the large and middle tiers changed, and the prices stayed the same. Other companies' models weren't checked, so they aren't here. On the day you use it, fill in the same columns from the official documentation of the company you use.

| Tier | Model | API ID | Input / output (per million tokens) | Comparative latency | What the official documentation says it's for |
| --- | --- | --- | --- | --- | --- |
| Top | Claude Fable 5.2 | `claude-fable-5-2` | $8 / $40 | Moderate | Demanding reasoning and long-horizon agentic work |
| Large | Claude Opus 5.6 | `claude-opus-5-6` | $4 / $20 | Moderate | Long-running agentic coding and knowledge work. "If you're unsure which model to use, start with" this one |
| Middle | Claude Sonnet 5.6 | `claude-sonnet-5-6` | $2 / $10 | Fast | A balance of speed and intelligence |
| Small | Claude Haiku 5.5 | `claude-haiku-5-5` | From $0.10 / $0.50 | Fastest | High-volume work that has to be fast, such as classification, extraction and routing |

- All four models have a context of 1 million tokens and a maximum output of 128,000 tokens.
- Haiku 5.5's price is for prompts of up to 100,000 tokens. Above that it's $0.50 / $2.50. The other three cost the same up to 1 million tokens.
- The batch API is 50% off, and input read from the cache costs only 2.5 to 10% of the base input price (the rate differs by model).
- If you don't set an effort level, Fable 5.2 runs at `high` and the other three at `medium`.
- Comparative latency compares models of the same period with one another. The actual time depends on the length of the input, the length of the output, and the effort level.

This table is the part of the book that will go out of date fastest. When the models change, it's the only thing you need to swap.

---

## B.9 Write instruction files for people

It's easy to think that since AI will read the file, it should be written the way AI reads best. When this book was being written, there was a rule like that too: "in every guideline, how AI interprets it comes before how people do". OpenAI also says that whatever the agent can't access "effectively doesn't exist", and tells you to make your repository easy for agents to read, so it isn't a strange idea.

But after living with this rule, I turned it around. **Instruction files have to be something people can read and correct.**

- In the end it's people who correct instruction files. Instructions that are hard for people to read pile up without anyone touching them (3.2).
- Today's models read writing meant for people well enough. There is less to gain from a special format just for AI.
- To do what chapter 6 calls weighing what a line does against what it costs, a person has to be able to recognize the purpose of each line.

In short, people and models read **the same document**, and that document is written **for people**. Formats only the model needs (schemas, configuration values) go in the tool's settings, not in the instruction file.

---

## B.10 The levers for managing context

This section puts chapters 8 and 9 into an agent environment. It's about Claude Code and the Claude API, checked in the official documentation on December 23, 2026. The table of levers below follows the way an Anthropic article of April 2026 lays them out.

### Not to save the window, but because the job has changed

A year ago, saving the context window was a big concern. Now most current Claude models hold 1 million tokens, and Claude Code summarizes automatically before it fills up. The Claude Code documentation, too, has moved "manage the window aggressively" to the advice you can stop following. It does still recommend **clearing when the job changes**, because the answers get better and it costs less.

| Situation | Lever | What stays |
| --- | --- | --- |
| Same job, and everything so far is needed | Just go on | Everything |
| It went down the wrong path | Rewind (`/rewind`) | Up to where it branched off. The failed attempt drops out |
| Same job, but a lot of clutter | A summary with a direction (`/compact focus on the auth fix`) | A summary. You can say yourself what to keep |
| Starting a different job | Clear (`/clear`) + a record you wrote yourself | Only what you chose |
| Big research where you only need the conclusion | A subagent | Only the result comes back |

Often it's better to **rewind and give the job again** than to correct a wrong answer in words. When you add a correction, the failed attempt stays in the context as well. For the same reason, the current Claude Code documentation recommends that if two corrections haven't worked, you don't make a third, but clear (`/clear`) and write the instructions again.

### What has to survive a summary

Automatic summaries lose things. Whether something survives depends on where you wrote it.

| Where you wrote it | After a summary |
| --- | --- |
| CLAUDE.md in the project root | Read again from disk |
| Something said only in the conversation | Stays if the summary includes it, disappears if not |
| CLAUDE.md in a subfolder, rules with paths attached | Loaded when those files are touched again |

So put lines that must not be crossed in the root file and not in the conversation, and lines that must not be crossed even once in hooks and permissions (B.1). In a 2026 study that tested several ways of summarizing, constraints slipped into long logs of around 100,000 tokens survived the summary only about 17% of the time on average. When the constraints alone were pulled out and attached after the summary, that went above 90% (Wang et al., July 2026). But this is the share of constraints that were still there, not the share that were followed. In the same study's inbox experiment, even when the model was told again after the summary, it still broke the constraint in 13 of 100 runs (8.3).

### Handover files

When you hand over a session, add the four parts from 8.3 to the progress file from B.5. **Approaches you dropped, and why,** are especially valuable, because those are what a new session tries again first. Watch out for two things.

- **Write down how far a permission goes.** If the instructions say something vague like "Some actions need approval", an agent easily writes prohibitions that don't exist into its handover summary. In an experiment with two small open models, changing this sentence in the system prompt to "Only actions that the rules or the user's request say need approval require it" cut summaries like that from 1.8% to 0.3% (Chu, November 2026). That sentence is only right if you've written every action that needs approval into the rules. If you aren't confident you've listed them all, also write "even if it isn't on the list, anything that can't be undone or that reaches someone else needs approval". This addition is this book's suggestion, and not a sentence the experiment tested.
- **Don't have it rewrite the whole thing.** Have it correct only what changed, and keep it in git. There is a case where rewriting all the notes shrank 18,000 tokens to 122 and brought performance below what it was with no notes (Zhang et al., October 2025).

### When several tools and repositories use the same decision

- **One original, and point to it.** Don't write the same thing twice in `AGENTS.md` and `CLAUDE.md`. In a repository without a `CLAUDE.md`, Claude Code now reads `AGENTS.md` directly (from v2.1.277). If both are there, by default it reads only `CLAUDE.md`, so in that case import the other with `@AGENTS.md` in `CLAUDE.md`. But files imported with `@` are also read at the start, so **this doesn't save any context.** To have something read only when it's needed, move it into a skill, or into a rule with a path attached.
- **Keep organization-wide instructions short.** A CLAUDE.md that an administrator deploys to every machine can't be left out through an individual's exclude setting. The only exception is a session that has turned off reading CLAUDE.md altogether. That means it goes into the context of nearly every job, so keep in it only what 9.5 described: the lines no team may cross, and the order in which the organization puts things first. What has to be blocked gets blocked not by this file but by the permissions in managed settings.
- **Context files aren't always a gain.** Here are the numbers from the study in B.1. Instruction files written by AI raised cost by more than 20% on average. Files written by developers themselves raised the success rate a little (though not in a statistically clear way), and also raised cost by up to 19%. Leave out overviews the agent can work out from the repository, and keep only the decisions it can't.
- **The effect of shared memory isn't confirmed yet.** According to an article by two developers at SAP, the company has some teams running a store where what agents learn is shared across the organization. Of 900 submissions, about half (46%) didn't leave a single new memory, and nearly all of those they looked at repeated something that was already there. Whether it helps with actual work, they said, is still being measured (July 2026). If you build one yourself, start with three fields: **who wrote it, what replaces what, and who can see it.** Only the first of these is in that article's format. The other two are this book's suggestion.

### When you build directly on the API

For long conversations, server-side summarizing (compaction) is the default choice, and if you want to clear out only old tool results, use context editing. Both are still in beta. If the default summary leaves out something important, you can write the summarizing instructions yourself. Don't delete the original log your app keeps.

---

## B.11 Signs that this appendix is out of date

- The models in the table in B.8 have dropped off the "latest models" list in the official documentation
- The recommended length for a root instruction file has changed a lot in the official documentation
- Reports pile up that several agents writing at the same time works reliably
- Tools start doing what the "With a tool" column in B.1 says by default
- Reports pile up that constraints mentioned in passing no longer drop out in automatic summaries

---

## Sources

Anthropic's model and pricing documentation, the Claude Code memory documentation and the server-side fallback documentation were checked on December 23, 2026. The rest was checked on December 12, 2026.

- Anthropic, Models overview: https://platform.claude.com/docs/en/models/overview
- Anthropic, Pricing: https://platform.claude.com/docs/en/about-claude/pricing
- Claude Code memory documentation: https://code.claude.com/docs/en/memory
- Claude developer documentation, Server-side fallback: https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback/server-side-fallback
- OpenAI, Harness engineering (February 2026): https://openai.com/index/harness-engineering/
- Gloaguen et al., Evaluating AGENTS.md: https://arxiv.org/abs/2602.11988
- Anthropic, Building effective agents (December 2024): https://www.anthropic.com/engineering/building-effective-agents
- Anthropic, Multi-agent research system (June 2025): https://www.anthropic.com/engineering/multi-agent-research-system
- Cognition, Multi-Agents: What's Actually Working (April 2026): https://cognition.com/blog/multi-agents-working
- Anthropic, Effective harnesses for long-running agents (November 2025): https://anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic, Harness design for long-running apps (March 2026): https://anthropic.com/engineering/harness-design-long-running-apps
- Anthropic, Demystifying evals for AI agents (January 2026): https://anthropic.com/engineering/demystifying-evals-for-ai-agents
- Birgitta Böckeler, a comparison of three SDD tools (October 2025): https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- Rumiantsau, Fokeev, Semantic Layers for Reliable LLM-Powered Data Analytics (April 2026, checked December 22, 2026): https://arxiv.org/abs/2604.25149

B.10 was checked on December 23, 2026, against the materials below.

- Claude Code, Best practices: https://code.claude.com/docs/en/best-practices
- Claude Code, Context window (what stays after a summary): https://code.claude.com/docs/en/context-window
- Anthropic, Using Claude Code: session management and 1M context (April 2026; the table of levers and the advice to rewind): https://claude.com/blog/using-claude-code-session-management-and-1m-context
- Claude developer documentation, Compaction: https://platform.claude.com/docs/en/build-with-claude/compaction
- Claude developer documentation, Context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing
- Wang et al., Lost in Context Compaction (July 2026, preprint): https://arxiv.org/abs/2608.11242
- Chu, When Do Summaries Become Instructions? (November 2026, preprint, single author): https://arxiv.org/abs/2611.06545
- Zhang et al., Agentic Context Engineering (October 2025, ICLR 2026): https://arxiv.org/abs/2510.04618
- Dhanyamraju, Raghav, Shared Organizational Memory for Enterprise Coding Agents (SAP, July 2026, preprint): https://arxiv.org/abs/2608.00122

---

**Previous**: [Appendix A. How to do it in 2026, without code](appendix-a-non-developers-2026.md) | **Next**: [Appendix C. Instructions shared by several people](appendix-c-shared-instructions.md)
