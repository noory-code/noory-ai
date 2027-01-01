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

After the release commit, merge `origin/main` into the release branch only as required
[just before merging the release pull request](../../../AGENTS.md#branches-and-pull-requests)
or when the branch must take a new card.

The merge puts new entries in the released section, causing
`python3 stage/scripts/release_plugin.py <plugin-directory> --check-released` to fail.
CI runs this check for `stage/`. If the merge brought in any cards, move their entries to
`## Unreleased` and run the check before pushing.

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
