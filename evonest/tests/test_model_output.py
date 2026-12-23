"""Tests for reading JSON a model wrote."""

from __future__ import annotations

import json

import pytest

from evonest.core.model_output import as_list, as_text, extract_json_object

KEYS = ("findings",)


@pytest.mark.parametrize(
    "output",
    [
        '```json\n{"findings": [1]}\n```',
        '```json\r\n{"findings": [1]}\r\n```',
        '```JSON\n{"findings": [1]}\n```',
        '```\n{"findings": [1]}\n```',
        '{"findings": [1]}',
        '```jsonc\n{"findings": [1]}\n```',
        'I checked the release notes.\n\n{"findings": [1]}\n\nThat is all.',
        # The answer follows a quoted config file, or precedes one
        '```json\n{"scripts": {}}\n```\nSo:\n```json\n{"findings": [1]}\n```',
        '```json\n{"findings": [1]}\n```\nBased on:\n```json\n{"scripts": {}}\n```',
        '```json\n{"broken": \n```\n```json\n{"findings": [1]}\n```',
    ],
)
def test_extract_json_object_finds_the_answer(output: str) -> None:
    assert extract_json_object(output, KEYS) == {"findings": [1]}


def test_code_fence_inside_a_string_does_not_cut_the_object() -> None:
    data = {"findings": [{"summary": "Run:\n```json\n{}\n```\nthen test"}]}
    assert extract_json_object(f"```json\n{json.dumps(data)}\n```", KEYS) == data


@pytest.mark.parametrize(
    "output",
    [
        "",
        "no json",
        "```json\n[1, 2]\n```",
        '```json\n{"a": \n```',
        # Cut off: the item inside is not the answer
        '```json\n{"findings": [\n  {"title": "x"},\n  {"tit',
    ],
)
def test_extract_json_object_none(output: str) -> None:
    assert extract_json_object(output, KEYS) is None


def test_as_list_and_as_text() -> None:
    assert [as_list(None), as_list("a"), as_list(["a"])] == [[], ["a"], ["a"]]
    assert [as_text(None), as_text(8), as_text(["a", None, 2])] == ["", "8", "a, 2"]
    assert as_text({"area": "src", "why": "untested"}) == "src, untested"
