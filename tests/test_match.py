"""Similarity scoring tests. No network."""

from __future__ import annotations

from src.match import class_overlap, score


def test_identical_marks_score_one():
    m = score("ACME", "ACME")
    assert m.score == 1.0
    assert m.look_alike == 1.0


def test_typo_caught_by_lookalike():
    m = score("Acme Corp", "Acmee Corp")
    assert m.look_alike >= 0.85
    assert "look-alike" in m.notes


def test_phonetic_match_caught():
    # "Phyzer" and "Pfizer" sound the same.
    m = score("Pfizer", "Phyzer")
    assert m.sound_alike == 1.0


def test_unrelated_marks_score_low():
    m = score("Apple", "Microsoft")
    assert m.score < 0.4


def test_token_overlap_catches_swapped_word_order():
    m = score("Pipely Sales", "Sales Pipely")
    assert m.look_alike > 0.9


def test_class_overlap_missing_returns_true():
    assert class_overlap(None, ["009"]) is True
    assert class_overlap(["009"], None) is True
    assert class_overlap([], ["009"]) is True


def test_class_overlap_disjoint_returns_false():
    assert class_overlap(["009"], ["042"]) is False


def test_class_overlap_intersecting_returns_true():
    assert class_overlap(["009", "042"], ["042", "025"]) is True


def test_stopwords_dont_dominate_overlap():
    # "the" and "of" shouldn't count as meaningful overlap
    m = score("The Acme Co", "The Beta Co")
    assert m.token_overlap < 0.5
