# Plainly

Plainly is a set of writing rules for Claude Code. While it is on, Claude is asked to answer first and
then stop, to say what it has not checked, and to explain terms you may not know. It works in whatever
language you use. A second set of rules, written in Korean, applies only when Claude writes Korean.

It is one Markdown file, an [output style](https://code.claude.com/docs/en/output-styles), that Claude
Code adds to its instructions. It has no hook, and no code runs.

| | |
|---|---|
| Works in | Claude Code only. Codex has no output styles. |
| Is it on? | [Ask Claude](#check-that-it-is-on). `/output-style` does not show it. |
| Turn it off | `/plugin disable plainly@noory-ai` |
| Cost | [About 7,000 characters of instructions](#what-it-costs) with every request. No key, no service. |

## Install

Inside a Claude Code session:

```text
/plugin marketplace add noory-code/noory-ai
/plugin install plainly@noory-ai
```

Then start a new session.

### Check that it is on

Ask Claude in the new session:

```text
What is the name of the output style in your system prompt?
```

The answer should be Plainly. If it is not, run `/plugin` and look for plainly on the **Installed** tab.

`/output-style` does not tell you. It shows the style you picked yourself, so it says `default` while
Plainly is in use. If you pick another style there, Claude Code saves your choice and still uses
Plainly until you turn the plugin off.

## What changes in English

Here is the kind of report an agent writes after a fix, then the same report under Plainly's rules.
Both were written by hand to show the rules; they are not recorded output.

> **Before:** The implementation of the retry logic has been successfully completed, and failed uploads
> are now subject to a maximum of three retry attempts. This should resolve the reported failures.
> Testing has not yet been performed. In summary, the upload flow is now robust and reliable.

> **After:** A failed upload is now retried up to three times. I haven't run the tests, so I don't know
> yet whether this fixes the failures you reported.

The facts are the same: three retries, tests not run. What went is the guess stated as a result
("robust and reliable") and the summary that repeated the answer. The doubt now stands next to the
claim it belongs to.

## What the rules cover

The rules govern how a sentence reads, never what a file must contain. They apply to everything
written for a person: replies, documents, commit messages, comments, records.

| Rule | What it asks for |
|---|---|
| Honesty | Say what is unverified right where the claim is made; use "may" and "might" for guesses. |
| Meaning | Keep the facts, numbers, conditions, and doubts when rewriting. |
| Language | Write in the reader's language from the start instead of translating an English sentence. |
| Vocabulary | Explain a term this reader may not know; keep the technical terms they already use. |
| Brevity | Cut repetition, not steps. Answer, then stop. Keep the length and format you asked for. |
| Register | Use the polite form in languages whose grammar marks politeness, such as Korean and Japanese. |

These instructions guide what Claude writes. They do not check its answers, and they do not
guarantee accuracy. Claude Code does not give output styles to
[subagents](https://code.claude.com/docs/en/sub-agents), so the rules do not reach what a subagent
writes by itself.

### The Korean section

The rest of the style file is written in Korean and applies only when Claude writes Korean. If you
use Claude in any other language, the rules above are the ones that apply to you.

The section gives three steps: express actions and states directly, choose familiar words that
preserve the meaning, and split long sentences without dropping conditions. It keeps
established technical terms and permits short noun phrases for buttons and titles; a table cell
that explains something is written as a sentence. Korean builds a sentence around its verb where
English builds it around nouns, so the section asks the writer to rebuild a noun-centered sentence
rather than swap its words, especially when reporting after reading English code, logs, or command
output. It names a few words people do not say, with what to write instead, and forbids dropping
particles, endings, or verbs to save characters. Sentences longer than 15 space-separated units
prompt another look; this is an editing cue, not a grammar rule or a hard limit.

The section ends with a silent check that compares actors, objects, actions, conditions, certainty, and
missing or added facts with the source. In particular, an unmeasured effect must not become an
assumed improvement.

## What it costs

The rules are about 7,000 characters, a little more than half of them in the Korean section. The whole
file goes with every request in your main conversation, whichever language you use, and counts as
input. After the first request in a session Claude Code normally reads it from its cache, which costs
less. `claude plugin details plainly` shows about 0 tokens because it does not count output styles.

## Turning it on and off

The style declares `force-for-plugin: true`, so enabling the plugin applies it; no `outputStyle`
setting is needed. While the plugin is enabled, Claude Code uses this style in place of whatever
`outputStyle` names, so using another output style means disabling the plugin:

```text
/plugin disable plainly@noory-ai
```

To turn it on again:

```text
/plugin enable plainly@noory-ai
```

Start a new session after either one, so that the change is sure to apply. If another plugin also
forces its own style, Claude Code uses the one it loads first. In safe mode (`claude --safe-mode`)
Claude Code loads no plugins you installed, so Plainly does nothing there.

Claude Code does not update plugins from this marketplace by itself unless you turn that on. To get a
newer version, run `claude plugin update plainly@noory-ai` in a terminal. To remove Plainly, run
`/plugin uninstall plainly@noory-ai`.

## Coding instructions

Claude Code removes its default coding instructions from the system prompt for a custom output style
that does not ask to keep them. Plainly governs how a sentence reads and says nothing about how
code is written, so the style declares `keep-coding-instructions: true`.

An unknown key in a style file's frontmatter is discarded without a warning, so a misspelling of
that key would load fine and drop the instructions in silence. The test suite asserts the exact
spelling.

## Development

`output-styles/plainly.md` is the whole plugin. Edit it directly; nothing is generated.

Run the tests from the `plainly/` directory in a clone of the repository. They also read the
marketplace file above it, which the installed copy does not have:

```text
python3 -m unittest discover -s tests -q
```

To see the style load without releasing the plugin, run from the repository root:

```text
claude -p "hello" --plugin-dir plainly --debug-file log.txt
```

`log.txt` then has the line `Using forced plugin output style: plainly:Plainly`.

## Evals

`evals/` holds cases for `claude plugin eval`. Each case is a `prompt.md` and one or more
`graders/*.md`; nothing in the folder runs. The command asks every case with the plugin enabled
and again without it, and reports the score difference. Four of the five cases check Korean answers.
No case checks the writing of English answers yet.

| Case | What it checks |
|---|---|
| `style-active` | The session names Plainly as its output style. Without the plugin it always fails; if it also fails with the plugin, the style no longer loads. |
| `work-report` | A translated Korean report has no em dash, no "재측정", and no chained "의". |
| `two-axes` | A Korean translation of a text about two axes has no em dash and no "축". |
| `live-test` | A Korean translation of a text about a live test has no em dash and no "실기"/"실측". |
| `explain-to-colleague` | A Korean explanation has no em dash and no noun with "을"/"를" followed by "진행하다"/"수행하다"/"실시하다". Things people do hold or run, such as "회의" (a meeting), are allowed. |

The four Korean cases also need Korean text in the answer, so an error message or an English answer
does not pass.

The graders are regular expressions, so a run costs only the Claude sessions it starts: 26 of them.
`style-active` sets `runs: 1`, the other four cases use the default of three, and each run happens
twice, with the plugin and without it. The graders check the shape of a sentence, not whether it kept the
meaning; read the answers for that. Run from the repository root:

```text
claude plugin eval ./plainly --trust-plugin
```

Keep the `./`. Without it, Claude Code tests the installed plugin of that name, if you have one, and
not your edited copy.

`--trust-plugin` answers the first-run prompt that asks whether you trust this plugin directory.
Results go to `plainly/evals/results/`, which git ignores. Claude Code also publishes the HTML report
to your claude.ai account when the account supports it; add `--no-publish` to keep it on your machine.
