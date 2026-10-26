"""Each manifest syntax's comments are removed and its strings kept whole (BDL-UX #475).

``beadloom-8xcv``. :mod:`beadloom.onboarding.scanner.manifest_comments` is what the readers of
:mod:`~beadloom.onboarding.scanner.project_facts` read through. These pin the lexing rule: a
comment marker inside a string is part of the string, a quote inside a comment opens nothing,
and whichever of the two opens first wins.
"""

from __future__ import annotations

from beadloom.onboarding.scanner.manifest_comments import (
    groovy_without_comments,
    ruby_without_block_comments,
    toml_without_comments,
    xml_without_comments,
)


class TestToml:
    def test_a_comment_is_removed_and_its_line_break_kept(self) -> None:
        assert toml_without_comments('a = "x"  # it\'s "y"\nb = 1\n') == 'a = "x"  \nb = 1\n'

    def test_a_hash_inside_each_string_form_is_kept(self) -> None:
        text = (
            'a = "x#y"\nb = \'x#y\'\nc = """x\n# y\n"""\nd = \'\'\'x\n# y\n\'\'\'\ne = "q\\"#r"\n'
        )

        assert toml_without_comments(text) == text

    def test_a_comment_line_holding_apostrophes_leaves_nothing(self) -> None:
        text = '[\n  "click",\n  # VitePress\'s own parser and markdown-it\'s port\n  "rich",\n]\n'

        assert toml_without_comments(text) == '[\n  "click",\n  \n  "rich",\n]\n'


class TestGroovy:
    def test_line_and_block_comments_leave_one_space(self) -> None:
        text = "a 'x:y:1' // 'n:nose:1'\n/* 'n:nose:2'\n */ b\n"

        assert groovy_without_comments(text) == "a 'x:y:1'  \n  b\n"

    def test_slashes_inside_a_string_are_kept(self) -> None:
        text = "url 'https://repo.example.invalid/m2'\nurl \"https://x/*y*/\"\n"

        assert groovy_without_comments(text) == text


def test_an_xml_comment_is_removed() -> None:
    assert xml_without_comments("<a><!-- <b>n</b>\n --><c/></a>") == "<a><c/></a>"


class TestRuby:
    def test_a_begin_end_block_is_removed(self) -> None:
        assert ruby_without_block_comments('gem "a"\n=begin\ngem "n"\n=end\ngem "b"\n') == (
            'gem "a"\n\ngem "b"\n'
        )

    def test_an_unterminated_block_runs_to_the_end(self) -> None:
        assert ruby_without_block_comments('gem "a"\n=begin\ngem "n"\n') == 'gem "a"\n'

    def test_begin_inside_a_line_is_no_block(self) -> None:
        text = 'gem "a" # =begin\ngem "b"\n'

        assert ruby_without_block_comments(text) == text
