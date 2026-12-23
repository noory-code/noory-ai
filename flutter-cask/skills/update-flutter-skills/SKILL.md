---
name: update-flutter-skills
user-invocable: true
description: Update all Flutter skills in the flutter-cask plugin. Reflect latest docs, add new skills, improve existing skills.
metadata:
  version: "1.2.0"
  category: meta
  type: unit
  style: procedural
  triggers: [update flutter skills, update-flutter-skills, flutter package guide update, skill update]
  uses: []
---

# Update Flutter Skills

> Keep Flutter skills in the `flutter-cask` plugin up to date.

This skill is for maintaining the plugin. Run it in a clone of the
[noory-ai repository](https://github.com/noory-code/noory-ai), not on the installed copy of the plugin,
which the next plugin update replaces. All paths below start at the directory that contains the clone.

## Input

```yaml
input:
  required: []
  optional:
    - name: target
      type: string
      desc: Specific skill name (e.g., flutter-freezed). If not specified, all skills are targeted.
    - name: action
      type: enum
      values: [update, add, list, check]
      desc: "update: update an existing skill | add: add a new skill | list: list all skills | check: check if up to date"
```

## Output

```yaml
output:
  side_effects:
    - updated: noory-ai/flutter-cask/skills/{skill-name}/SKILL.md
    - updated: noory-ai/flutter-cask/skills/{skill-name}/references/*.md
```

## Actions

```yaml
actions:
  - action: list
    do: retrieve skill list
    pseudo: |
      ls noory-ai/flutter-cask/skills/
      for each skill: read SKILL.md metadata (name, version, triggers)
      print summary table

  - action: check
    do: check if latest
    pseudo: |
      for each skill in target:
        read the code samples in SKILL.md and references/*.md
        read the package changelog on pub.dev
        report skills whose samples use an API the changelog lists as removed or renamed
        # metadata.version is the version of the skill, not of the package: do not compare the two

  - action: update
    do: update skill
    pseudo: |
      for each skill in target:
        fetch latest documentation (the context7 MCP server if connected, otherwise pub.dev)
        update SKILL.md (installation, usage, common issues)
        update references/*.md (code examples, patterns)
        add a line under "## Unreleased" in noory-ai/flutter-cask/CHANGELOG.md

  - action: add
    do: add new skill
    pseudo: |
      create noory-ai/flutter-cask/skills/{name}/
      create SKILL.md (frontmatter + guide)
      create references/ (if references_criteria below is met)
```

## Skill Structure Rules

```yaml
structure:
  required:
    - SKILL.md: frontmatter(name, description, metadata) + guide
  optional:
    - references/: detailed code examples, pattern docs

frontmatter:
  name: kebab-case
  metadata:
    version: version of the skill, not of the package
    category: flutter-lib | flutter-firebase | flutter-tool | flutter-test
    type: unit
    style: guide
    triggers: [keyword list]

references_criteria:
  # create references/ only if two or more of these are true
  any_two_of:
    - major_use_cases: three or more distinct main use cases
    - advanced_patterns: needs complex architecture or advanced patterns
    - code_generation: generates code with build_runner and uses annotations
    - platform_config: complex native setup per platform
    - content_size: Quick Reference section is longer than 100 lines

  examples:
    needs_references: [riverpod, go-router, freezed, firebase-messaging]
    no_references: [package-info, share, connectivity]
```

## Completion Checklist

- [ ] Target skill identified
- [ ] Latest docs verified (context7 or pub.dev)
- [ ] SKILL.md updated (installation, usage)
- [ ] references/ updated (code examples)
- [ ] Line added under `## Unreleased` in `flutter-cask/CHANGELOG.md`; `metadata.version` left as it is

---

## Changelog

### [1.2.0] - 2026-03-07
- Standardize when a skill gets a references directory

### [1.1.0] - 2026-03-01
- Initial release
