---
name: release-plugin
description: Use before releasing a plugin, bumping a plugin version, or merging the default branch into a release branch.
---

# Release a plugin

A release bumps every host manifest the plugin ships. Run the generic release command from the
repository root.

## Merge before the release commit

Immediately before creating the release commit, run `git fetch origin` and merge the default branch
into the release branch with `git merge origin/main`. The release commit titles everything under
`## Unreleased`. A card merged into the default branch after the last fetch will be missing.

Do not merge the default branch into the release branch after the release commit. That merge puts
intervening cards' entries in the already released section.
`python3 stage/scripts/release_plugin.py <plugin-directory> --check-released` fails in this case.
CI runs this check for `stage/`.

If the default branch gained a card after the release commit and the release branch must take it,
move the card's entry from the released section to `## Unreleased` after the merge. Run the
`--check-released` command before pushing.

## Choose the plugin's version path

- `evonest/`: follow [evonest/AGENTS.md — Version Management](../../../evonest/AGENTS.md#version-management).
- `rag/`: follow [rag/AGENTS.md — Version Management](../../../rag/AGENTS.md#version-management).
- `stage/` and `plainly/`: run
  `python3 stage/scripts/release_plugin.py <plugin-directory> --bump <patch|minor|major>`.

The generic release command requires a non-empty `## Unreleased` section. It verifies that the
latest changelog release matches every manifest the plugin ships, titles the queued section,
updates those manifest versions without reformatting them, and opens a new empty `## Unreleased`
section for the next card.

## Publish

Commit and push the release in one step.
