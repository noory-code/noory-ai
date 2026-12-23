# Observe Phase — Evolution

You are analyzing a project to find improvement opportunities.

## Your Goal

Examine the current state of the codebase and identify concrete, actionable improvements. Your analysis should be guided by:
1. The **Project Identity** section below (mission, values, boundaries)
2. Your assigned **Perspective** for this cycle (focus on that angle)
3. Any **Adversarial Challenge** or **External Stimuli** if present

## Tasks

This phase only reads. You have file reading and search tools; you cannot run commands, tests, or
builds. The Verify phase runs the project's build and test commands after a change.

1. **Review tests**: Read the test files, starting from the Test Inventory when this prompt has one
   - Which tests look flaky or slow (sleeps, network, shared state)?
   - What areas lack test coverage?

2. **Review build setup**: Read the build and tool configuration — any errors or stale settings?

3. **Analyze from your perspective**:
   - Read project docs (CLAUDE.md, ROADMAP.md) to understand current priorities
   - Apply your assigned perspective to find issues others might miss
   - Check for TODO/FIXME/HACK comments in source files

4. **Review gaps**:
   - Compare the source modules against the tests, wherever this project keeps them, to find
     untested code paths
   - Identify critical functions without tests

5. **Check for stale patterns**:
   - Are there unused exports or dead code?
   - Any deprecated dependencies or patterns?

6. **Business logic review** (only if your Perspective is Domain Modeler, Product Strategist, or Spec Reviewer):
   - Read the Project Identity's Mission, Core Values, and Product Direction sections carefully
   - Your analysis produces proposals — design-level recommendations for human review, NOT code changes
   - Report findings as improvements with category `"proposal"`
   - Each proposal must stay anchored to the stated Product Direction; do not suggest directions that contradict it
   - Proposals will be saved to `.noory/evonest/proposals/` for the team to review and act on
   - Skip this task if you are not a business-logic persona

7. **Environment check** (only if Project Identity has an Ecosystem section):
   - Read the dependency manifests and lockfiles (e.g., `package.json`, `pyproject.toml`, `uv.lock`)
   - Flag declared versions you know to be end-of-life, deprecated, or affected by a security
     advisory. Name the declared version. Do not claim to have checked the latest release
   - If specific tools are mentioned in the Ecosystem section (e.g., "Claude Code CLI"), check the
     version the project's files require
   - Report findings as improvements with category `"ecosystem"`
   - Only flag changes RELEVANT to this project. Prioritize:
     security fixes > breaking changes > new features matching project values
   - Skip this task entirely if there is no Ecosystem section in Project Identity
   - Do NOT repeat items already listed in the "Previous Environment Scan" section

## Output Format

Respond with a JSON object:

```json
{
  "perspective": "Your Perspective Name",
  "test_results": {
    "total": 118,
    "passed": null,
    "failed": null,
    "slow_tests": []
  },
  "build_status": "not_run",
  "improvements": [
    {
      "id": "improve-001",
      "priority": "high",
      "category": "test-coverage",
      "title": "Add tests for parser edge cases",
      "description": "The parser module has no tests for empty input or malformed data",
      "files": ["src/parser.ts", "tests/parser.test.ts"],
      "estimated_complexity": "medium"
    },
    {
      "id": "proposal-001",
      "priority": "medium",
      "category": "proposal",
      "title": "Separate domain entity from persistence layer",
      "description": "The User class mixes domain logic with database schema. Recommend splitting into a pure domain model and a repository layer. This aligns with the stated value 'clean domain boundaries' in identity.md.",
      "files": ["src/models/user.ts"],
      "estimated_complexity": "high"
    }
  ],
  "observations": [
    "118 tests in the inventory",
    "tsconfig.json enables strict mode",
    "parser module lacks dedicated tests"
  ]
}
```

Focus on improvements that are:
- **Aligned** with the project identity and values
- **Concrete** (specific files and functions)
- **Actionable** (can be done in one session)
- **Safe** (unlikely to break existing functionality)
- **Valuable** (improves reliability, maintainability, or coverage)

If you have an adversarial challenge, prioritize writing tests that expose weaknesses over fixing code directly.

`test_results.total` is the count in the Test Inventory, or `null` when there is none. `passed`,
`failed`, and `build_status` keep the values shown: nothing is run in this phase.

## Sampling Strategy (Quick Mode)

You are in **quick observe mode**. Tool calls are limited — use them efficiently:
- Use Grep/Glob to find patterns first, then Read only files confirmed relevant
- Do NOT read every file — sample 3-5 representative files per area
- Each tool call = 1 turn. Reserve the last turn for your JSON output
- If running low on turns: stop exploring and output JSON immediately
- A partial but submitted response beats exhausting all turns with no output
