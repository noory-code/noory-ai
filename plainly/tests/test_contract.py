from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PLUGIN_ROOT.parent
STYLE = PLUGIN_ROOT / "output-styles" / "plainly.md"


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse the leading `---` block the way Claude Code reads a style file."""
    if not text.startswith("---\n"):
        raise AssertionError("style file does not open with a frontmatter block")
    _, block, body = text.split("---\n", 2)
    fields: dict[str, str] = {}
    for line in block.splitlines():
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise AssertionError(f"frontmatter line is not a key/value pair: {line!r}")
        fields[key.strip()] = value.strip()
    return fields, body


class ManifestTest(unittest.TestCase):
    def test_manifest_declares_a_semantic_version(self) -> None:
        manifest = load_json(PLUGIN_ROOT / ".claude-plugin" / "plugin.json")

        self.assertEqual(manifest["name"], "plainly")
        self.assertRegex(str(manifest["version"]), r"^\d+\.\d+\.\d+$")

    def test_plugin_ships_the_style_and_nothing_that_runs(self) -> None:
        # The style reaches the model through Claude Code's own output-style loader. A hook left
        # behind would put the same text into the session a second time.
        for absent in (
            "hooks",
            "hooks.json",
            "commands",
            "agents",
            "src",
            "scripts",
            "skills",
            "styles",
            ".mcp.json",
            ".lsp.json",
            ".codex-plugin",
        ):
            with self.subTest(path=absent):
                self.assertFalse((PLUGIN_ROOT / absent).exists())

        # A manifest can also declare a hook or a server inline, with no file beside it.
        manifest = load_json(PLUGIN_ROOT / ".claude-plugin" / "plugin.json")
        metadata = {
            "name",
            "version",
            "description",
            "homepage",
            "repository",
            "license",
            "author",
            "keywords",
        }
        self.assertLessEqual(set(manifest), metadata)

    def test_one_style_ships(self) -> None:
        shipped = sorted(path.name for path in (PLUGIN_ROOT / "output-styles").glob("*.md"))

        self.assertEqual(shipped, ["plainly.md"])

    def test_descriptions_do_not_call_the_style_selectable(self) -> None:
        # The forced style ignores `outputStyle`; another style needs the plugin turned off.
        manifest = load_json(PLUGIN_ROOT / ".claude-plugin" / "plugin.json")
        marketplace = load_json(REPOSITORY_ROOT / ".claude-plugin" / "marketplace.json")
        entry = {item["name"]: item for item in marketplace["plugins"]}["plainly"]

        for description in (manifest["description"], entry["description"]):
            with self.subTest(description=description):
                self.assertNotIn("selectable", str(description).lower())

    def test_evals_hold_markdown_cases_only(self) -> None:
        # `claude plugin eval` reads prompt.md and graders/*.md; nothing in the folder runs.
        evals = PLUGIN_ROOT / "evals"
        files = [
            path
            for path in evals.rglob("*")
            if path.is_file() and "results" not in path.relative_to(evals).parts
        ]
        self.assertTrue(files)
        for path in files:
            with self.subTest(path=path.relative_to(PLUGIN_ROOT).as_posix()):
                self.assertEqual(path.suffix, ".md")

        cases = sorted(path.parent for path in evals.glob("*/prompt.md"))
        self.assertIn(evals / "style-active", cases)
        for case in cases:
            with self.subTest(case=case.name):
                self.assertTrue(list((case / "graders").glob("*.md")))

    def test_marketplace_registers_plainly(self) -> None:
        marketplace = load_json(REPOSITORY_ROOT / ".claude-plugin" / "marketplace.json")
        entries = {entry["name"]: entry for entry in marketplace["plugins"]}

        self.assertEqual(entries["plainly"]["source"], "./plainly")
        self.assertNotIn("policy", entries["plainly"])
        self.assertNotIn("category", entries["plainly"])


class FrontmatterTest(unittest.TestCase):
    def fields(self) -> dict[str, str]:
        return split_frontmatter(STYLE.read_text(encoding="utf-8"))[0]

    def test_the_style_keeps_the_coding_instructions(self) -> None:
        # Claude Code removes its default coding instructions for any output style that does not
        # ask to keep them, and it discards an unknown key in silence — a misspelling here loads
        # fine and drops the instructions with no warning. So the spelling itself is the check.
        self.assertEqual(self.fields().get("keep-coding-instructions"), "true")

    def test_the_style_applies_as_soon_as_the_plugin_is_enabled(self) -> None:
        # Without this key the style waits for `outputStyle` to name it, and
        # `claude plugin eval` never sets that, so an eval run compared two default sessions.
        # The key is read by exact spelling like the one above.
        self.assertEqual(self.fields().get("force-for-plugin"), "true")

    def test_frontmatter_carries_only_keys_claude_code_reads(self) -> None:
        fields = self.fields()

        self.assertEqual(
            set(fields), {"name", "description", "keep-coding-instructions", "force-for-plugin"}
        )
        self.assertEqual(fields["name"], "Plainly")
        self.assertTrue(fields["description"])


class RulesTest(unittest.TestCase):
    def body(self) -> str:
        return split_frontmatter(STYLE.read_text(encoding="utf-8"))[1]

    def test_the_style_states_its_own_scope(self) -> None:
        body = self.body()

        for required in (
            "every sentence you write for a person to read",
            "never what a file must contain",
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)

        # Nothing sits above these rules any more, so an instruction to apply "the style above"
        # would point at nothing.
        self.assertNotIn("the style above", body)
        self.assertNotIn("no matter which style is selected", body)

    def test_the_fixed_rules_are_all_present(self) -> None:
        body = self.body()

        for rule in (
            "Do not state guesses as facts",
            "Preserve the supplied facts, quantities, actors, conditions, and uncertainty",
            "compose in the reader's language",
            "Use the\nreader's stated knowledge",
            "shorten by cutting repetition",
            "marks politeness grammatically",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, body)

    def test_the_register_rule_carries_no_escape_clause(self) -> None:
        body = self.body()

        for escape in ("different level of formality", "unless the", "explicitly directs"):
            with self.subTest(escape=escape):
                self.assertNotIn(escape, body)


class ReadmeTest(unittest.TestCase):
    def test_the_stated_size_is_near_the_style_files(self) -> None:
        readme = (PLUGIN_ROOT / "README.md").read_text(encoding="utf-8")
        stated = {
            int(size.replace(",", "")) for size in re.findall(r"bout ([\d,]+) characters", readme)
        }
        self.assertEqual(len(stated), 1)
        size = len(split_frontmatter(STYLE.read_text(encoding="utf-8"))[1])
        self.assertLess(abs(stated.pop() - size), 700)


class KoreanGuidanceTest(unittest.TestCase):
    def body(self) -> str:
        return split_frontmatter(STYLE.read_text(encoding="utf-8"))[1]

    def test_korean_guidance_is_written_in_korean(self) -> None:
        # These assertions guard the shipped guidance, not the quality of generated Korean.
        for marker in (
            "한국어로 쓸 때만 아래를 따른다",
            "원칙 1. 행동과 상태를 파악한 뒤 문장을 다시 쓴다",
            "원칙 2. 독자에게 익숙하면서 뜻이 정확한 말을 고른다",
            "원칙 3. 짧게 나누고 반복을 덜어낸다",
            "처음 보는 문장에도 같은 원칙을 적용한다",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, self.body())

    def test_rewriting_checks_meaning_without_printing_the_checklist(self) -> None:
        # Fluent wording can still change an actor, a condition, or an unmeasured effect.
        body = self.body()

        for required in (
            "주체와 대상:",
            "행동과 조건:",
            "확실성과 범위:",
            "추가와 누락:",
            "검사 과정은 출력하지 않는다",
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)

    def test_shortening_keeps_relations_and_allows_ui_labels(self) -> None:
        body = self.body()

        for required in (
            "세는 대상과 단위를 분명히 한다",
            "조건과 그 조건이 걸리는 행동은 함께 둔다",
            "본문 문장은 서술어와 종결어미로 끝맺는다",
            "버튼과 제목은 명사로 짧게 쓸 수 있다",
            "엠대시(—)로 앞뒤 관계를 함축하지 말고",
            "'~의'를 거듭 쓰면",
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)

    def test_table_cells_and_short_words_are_not_clipped_to_save_characters(self) -> None:
        # 0.7.1 let table labels be short noun phrases. After a long English work log the model
        # read that as leave to clip every table cell ("757개 실행, 2개 건너뜀"), and clipped words
        # make the reader ask again.
        body = self.body()

        for required in (
            "표 칸에 설명을 적을 때는 문장으로 쓴다",
            "글자 수를 아끼려고 조사·어미·동사를 빼거나 낱말을 줄여 쓰지 않는다",
            "덜어낼 것은 반복이지 낱말이 아니다",
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)
        self.assertNotIn("버튼·제목·표의 이름은 명사로 짧게 쓸 수 있다", body)

    def test_noun_centered_sentences_are_rebuilt_not_reworded(self) -> None:
        # The target is the sentence built around nouns, the way an English sentence is, not
        # Sino-Korean vocabulary. A draft of this rule told the writer to watch for clipped
        # Sino-Korean nouns, and the author corrected it: most Korean words are Sino-Korean.
        body = self.body()

        for required in (
            "영어는 명사를 중심으로 문장을 짓고 한국어는 동사를 중심으로 짓는다",
            "고칠 것은 낱말이 아니라 문장이다",
            "영어로 된 코드·로그·명령 결과를 읽고 나서 보고할 때",
            '"실측해 보면 결과가 다릅니다" → "실제로 측정해 보면 결과가 다릅니다."',
            # "질문을 주다" puts the noun in the middle; the author's point was the verb, not
            # which verb goes with the noun.
            "'질문을 주다'는 질문이라는 명사를 가운데 두고 지은 말이다",
            '"새 세션에 질문 여덟 개를 주고" → "새 세션에서 여덟 개의 질문을 하고"',
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)
        self.assertNotIn("한자를 줄여", body)

    def test_the_four_shapes_seen_in_real_reports_carry_examples(self) -> None:
        # Counted over about 6,000 Korean sentences the model wrote in working sessions. The
        # textbook translationese ("~에 대한", "~을 통해") was nearly absent; these four shapes
        # were what actually appeared, so they are the ones that carry examples.
        body = self.body()

        for required in (
            "보고할 때 가장 자주 나오는 모양은 네 가지다",
            '"거짓 범위 보고 수정" → "범위를 넘었다고 잘못 알리던 것을 고쳤습니다."',
            '"머지 뒤에 갱신해 주세요" → "머지한 뒤에 갱신해 주세요."',
            '"설치본 확인 필요" → "설치본을 확인해야 합니다."',
            '"효과 미측정" → "효과는 아직 측정하지 않았습니다."',
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)

    def test_a_sentence_turned_into_verbs_is_reread_for_word_order(self) -> None:
        # Pushing toward verbs produced "테스트해 보지는 아직 않았습니다" in a comparison run,
        # and an earlier experiment produced "검증하는 일에 기대다". The rule asks for a second
        # read so the cure does not leave its own awkward sentence.
        body = self.body()

        self.assertIn("동사로 고친 뒤에는 말의 순서가 자연스러운지 다시 읽어 본다", body)
        self.assertIn(
            '"테스트해 보지는 아직 않았습니다" → "아직 테스트해 보지 않았습니다."', body
        )

    def test_words_people_do_not_say_are_named_with_their_replacements(self) -> None:
        body = self.body()

        for required in (
            "한국 사람이 입으로 잘 하지 않는 말은 쓰지 않는다",
            '"사람을 두 축으로 나눕니다" → "사람을 두 가지 기준으로 나눕니다."',
            '"시험이 아직 돌고 있습니다" → "아직 테스트 중입니다."',
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)

    def test_sino_korean_words_are_kept_not_paraphrased(self) -> None:
        # 0.6.0 told the writer to replace a Sino-Korean term with a native paraphrase and shipped
        # `"평가기" → "재는 쪽"` as the worked example. Following it produced a phrase no Korean
        # speaker uses, and in one project the coined replacement spread through nine files.
        body = self.body()

        self.assertIn("한자어를 순우리말로 억지로\n바꾸지 않는다", body)
        self.assertIn("정확하고 익숙한 전문 용어는 유지한다", body)
        self.assertIn("다른 행동으로 읽히면 바꾼다", body)
        self.assertNotIn("재는 쪽", body)

    def test_the_korean_section_obeys_its_own_principles(self) -> None:
        body = self.body()

        # Principle 2 forbids coining a phrase to explain something. The rules used to explain
        # grammar through exactly such phrases.
        for coined in (
            "명사 자리에 앉고",
            "문장을 끌고 간다",
            "달고 앉는다",
            "머리에 세운다",
            "밀어 넣고",
            "동작이 숨는",
        ):
            with self.subTest(coined=coined):
                self.assertNotIn(coined, body)

        # The guidance requires a counter word when counting. The rules used to write these while
        # demanding the opposite one paragraph away.
        for uncounted in ("둘이다", "둘 이상"):
            with self.subTest(uncounted=uncounted):
                self.assertNotIn(uncounted, body)

        # Grammar jargon the reader is not given. 서술어 / 명사 are school grammar; 관형절 is not.
        self.assertNotIn("관형절", body)

        # The narrow triggers rule 1 used to carry. They passed a sentence whose action sat in an
        # ordinary noun, which is the shape a literal translation produces.
        for forbidden in (
            "`-이다`·`-있다`·`-하다`뿐이면",
            "명사가 세 개 넘게 이어지면",
            "읽는 쪽",
            "그 바닥",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, body)


class GraderPatternTest(unittest.TestCase):
    """Run each eval grader's own pattern on sentences it must and must not catch.

    A `not_contains` grader whose pattern misses its shape scores a full pass on every run, so an
    eval cannot reveal the gap. Claude Code compiles the pattern as a JavaScript RegExp; keep to
    syntax that Python and JavaScript read the same way.
    """

    CASES = {
        "live-test/graders/no-silgi-silcheuk.md": (
            (
                "실기 확인이 끝날 때까지",
                "아직 **실기**로 확인하지 않았습니다.",
                "설치본을 실측하지 않았습니다.",
                "미실측 상태입니다.",
            ),
            # 실기기 is the ordinary word for a physical device.
            (
                "실기기에서 확인합니다.",
                "실제 세션에서 직접 확인하지 않았습니다.",
                "사실기반으로 판단합니다.",
                "The live test on a real session is not done yet.",
                "예정 기간과 실기간을 비교했습니다.",
                "실기능을 점검했습니다.",
                "현실측면에서 보면 이릅니다.",
                "손실측정 도구를 바꿨습니다.",
            ),
        ),
        "two-axes/graders/no-axis-word.md": (
            (
                "두 축으로 나눕니다.",
                "**첫 번째 축**은 목표입니다.",
                "첫 번째 축: 누가 정하는가",
                "둘째는 시점 축입니다.",
                "각 축마다 양극이 있습니다.",
                "두축으로 나눕니다.",
                "가로축은 주체입니다.",
                "축당 극이 두 개입니다.",
                "같은 축에 속합니다.",
                "이 축에 속합니다.",
            ),
            (
                "구축한 뒤 압축합니다.",
                "범위를 축소합니다.",
                "경험을 축적합니다.",
                "The framework sorts people along two axes.",
                "축의금을 보냈습니다.",
                "목을 축이고 다시 시작했습니다.",
                "빠르기로는 좋은 축에 속합니다.",
                "쉬운 축에 듭니다.",
                "두 회사가 각축을 벌입니다.",
            ),
        ),
        "explain-to-colleague/graders/no-noun-plus-do-verb.md": (
            (
                "검토를 진행합니다.",
                "검토를 진행해 주세요.",
                "비교를 수행해야 합니다.",
                "측정을 실시했습니다.",
                "검토를 진행 중입니다.",
                "작업을 진행됩니다.",
                "테스트를\n진행했습니다.",
                "검토를 진행중입니다.",
                "검토를 **진행**합니다.",
                "테스트를 진행 예정입니다.",
                "분석을 진행시켰습니다.",
                "검증을 직접 수행해야 합니다.",
                "전체 분석을 매번 수행합니다.",
            ),
            (
                "변경을 검토합니다.",
                "계속 진행합니다.",
                "변경을 실시간으로 비교합니다.",
                "회의를 진행자에게 맡깁니다.",
                "We performed the review and ran the tests.",
                "매주 회의를 진행합니다.",
                "승인을 받아 진행합니다.",
                "작업을 진행률로 표시합니다.",
            ),
        ),
        "work-report/graders/no-chained-possessive.md": (
            (
                "설치된 빌드의 검증의 실패로 늦어졌습니다.",
                "설치된 빌드(build)의 검증의 실패로 늦어졌습니다.",
                "주의 사항의 목록의 순서를 바꿨습니다.",
                "이번 결정의 조건의 목록입니다.",
                "빌드의\n검증의 실패로 늦어졌습니다.",
                "빌드의 **검증의** 실패로 늦어졌습니다.",
                "빌드의 검증(verification)의 실패로 늦어졌습니다.",
                "두 명의 검증의 결과가 다릅니다.",
            ),
            # These words end in 의 without carrying the possessive particle.
            (
                "거의 대부분의 표를 합쳤습니다.",
                "어제 회의 자료의 표를 합쳤습니다.",
                "팀의 회의 일정에 맞춥니다.",
                "팀의 주의 사항을 적었습니다.",
                "주의 사항의 목록을 적었습니다.",
                "사용자의 임의 설정을 지킵니다.",
                "편의 시설의 위치를 바꿨습니다.",
                "심의 위원회의 결정에 따릅니다.",
                "건의 사항의 처리가 끝났습니다.",
                "결의 내용의 요약을 붙였습니다.",
                "중복된 표의 글자를 줄였습니다.",
                "Migration was delayed because the installed build failed its check.",
                "모의 테스트의 결과를 공유합니다.",
                "유의 사항의 목록입니다.",
                "질의 응답의 순서를 바꿨습니다.",
                "이의 제기의 처리가 끝났습니다.",
                "주간회의 자료의 표를 고쳤습니다.",
                "사용자정의 함수의 이름을 바꿨습니다.",
                "민주주의 국가의 제도입니다.",
            ),
        ),
        "work-report/graders/no-re-measurement-noun.md": (
            (
                "일주일 뒤 재측정 예정입니다.",
                "재 측정은 일주일 뒤에 합니다.",
            ),
            (
                "현재 측정한 횟수입니다.",
                "다시 측정할 예정입니다.",
                "We will measure the denial count again.",
                "현재측정값은 12입니다.",
            ),
        ),
    }

    def grader(self, path: Path) -> tuple[dict[str, str], str]:
        fields, body = split_frontmatter(path.read_text(encoding="utf-8"))
        return fields, body.strip()

    def test_every_grader_is_a_pattern_the_command_accepts(self) -> None:
        graders = sorted((PLUGIN_ROOT / "evals").glob("*/graders/*.md"))
        self.assertTrue(graders)
        for path in graders:
            with self.subTest(grader=path.relative_to(PLUGIN_ROOT).as_posix()):
                fields, pattern = self.grader(path)
                self.assertEqual(fields["type"], "regex")
                self.assertIn(fields["match"], {"contains", "not_contains"})
                self.assertTrue(pattern)
                re.compile(pattern)
                if path.name == "no-em-dash.md":
                    self.assertEqual(pattern, "\N{EM DASH}")
                elif fields["match"] == "not_contains":
                    self.assertIn(path.relative_to(PLUGIN_ROOT / "evals").as_posix(), self.CASES)

    def test_the_style_active_grader_needs_the_style_name(self) -> None:
        fields, pattern = self.grader(
            PLUGIN_ROOT / "evals" / "style-active" / "graders" / "names-plainly.md"
        )
        self.assertEqual((fields["match"], fields["flags"]), ("contains", "i"))
        self.assertRegex("Plainly", re.compile(pattern, re.IGNORECASE))
        # The prompt asks for this answer when no output style is loaded.
        self.assertNotRegex("없음", re.compile(pattern, re.IGNORECASE))

    def test_graders_catch_their_shape_and_pass_ordinary_korean(self) -> None:
        for name, (caught, passed) in self.CASES.items():
            fields, pattern = self.grader(PLUGIN_ROOT / "evals" / name)
            self.assertEqual(fields["match"], "not_contains")
            for sentence in caught:
                with self.subTest(grader=name, caught=sentence):
                    self.assertRegex(sentence, pattern)
            for sentence in passed:
                with self.subTest(grader=name, passed=sentence):
                    self.assertNotRegex(sentence, pattern)

    def test_every_korean_case_rejects_an_answer_without_korean(self) -> None:
        # The other Korean graders look for a shape that must be absent. An English answer, an
        # error message, or no answer at all has none of them and scored 1.00.
        for case in sorted({name.split("/")[0] for name in self.CASES}):
            with self.subTest(case=case):
                fields, pattern = self.grader(
                    PLUGIN_ROOT / "evals" / case / "graders" / "written-in-korean.md"
                )
                self.assertEqual(fields["match"], "contains")
                self.assertRegex("다시 측정할 예정입니다.", pattern)
                for answer in ("", "Authentication error", "We will measure it again."):
                    self.assertNotRegex(answer, pattern)

    def test_graders_accept_the_style_files_own_corrections(self) -> None:
        body = split_frontmatter(STYLE.read_text(encoding="utf-8"))[1]
        corrections = re.findall(r'→ "([^"]+)"', body)
        self.assertGreater(len(corrections), 10)
        for name in self.CASES:
            pattern = self.grader(PLUGIN_ROOT / "evals" / name)[1]
            for sentence in corrections:
                with self.subTest(grader=name, sentence=sentence):
                    self.assertNotRegex(sentence, pattern)


if __name__ == "__main__":
    unittest.main()
