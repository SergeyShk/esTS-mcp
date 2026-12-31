import re

from ests import SyntaxStats
from ests.constants import SYNTAX_STATS_DESC

from ests_mcp.analysis import Analysis, clean
from ests_mcp.groups.syntax import SE_NOTE, SYNTAX_NOTES, SYNTAX_REASONS, syntax_group


def test_syntax_group(semillas):
    stats, warnings = syntax_group(Analysis(semillas))
    assert set(SYNTAX_NOTES) | set(SYNTAX_REASONS) <= set(SYNTAX_STATS_DESC)
    assert {name: item["value"] for name, item in stats.items()} == {
        name: clean(value) for name, value in SyntaxStats(semillas).get_stats().items()
    }
    for name, item in stats.items():
        assert item["description"].startswith(SYNTAX_STATS_DESC[name])
    assert (
        stats["std_dependency_distance"]["description"]
        == SYNTAX_STATS_DESC["std_dependency_distance"]
    )
    assert stats["max_de_chain_len"]["description"].endswith("0 without chains")
    for name in ("p_passive", "se_passives_per_sent", "impersonal_se_per_sent"):
        assert stats[name]["description"].endswith(SE_NOTE)
    assert warnings == [
        f"Undefined on this text: {name} - {SYNTAX_REASONS[name]}"
        for name in ("mean_participle_clause_len", "mean_gerund_clause_len")
    ]


def test_syntax_spanish_constructions():
    text = "El aumento de la eficiencia del uso de los recursos fue aprobado. Se vive bien aquí."
    stats, _ = syntax_group(Analysis(text))
    assert stats["max_de_chain_len"]["value"] == 3
    assert stats["p_passive"]["value"] > 0


def test_syntax_undefined():
    """The undefined statistics are grouped by reason"""
    _, warnings = syntax_group(Analysis("El perro come carne."))
    assert warnings == [
        f"Undefined on this text: {name} - {SYNTAX_REASONS[name]}"
        for name in (
            "mean_coordination_chain_len",
            "mean_participle_clause_len",
            "mean_gerund_clause_len",
            "p_agentless_passive",
        )
    ] + [
        "Undefined on this text: pos_edit_distance, syntax_similarity - the similarity is "
        "computed over pairs of adjacent sentences, and the text has one sentence"
    ]
    _, warnings = syntax_group(Analysis("Lluvia."))
    assert warnings[0] == (
        "Undefined on this text: mean_dependency_distance, std_dependency_distance, "
        "max_dependency_distance, p_adjacent_dependencies - the sentences of the text have no "
        "links between words"
    )


def test_syntax_new_metric(monkeypatch):
    """A statistic of a new version of esTS without a note of the server keeps its description"""
    monkeypatch.setitem(SYNTAX_STATS_DESC, "ellipses_per_sent", "Ellipses per sentence")
    monkeypatch.setattr(SyntaxStats, "ellipses_per_sent", 0.5, raising=False)
    stats, _ = syntax_group(Analysis("El perro come carne."))
    assert stats["ellipses_per_sent"] == {"value": 0.5, "description": "Ellipses per sentence"}


def test_syntax_no_verbs():
    """The copula ser is an auxiliary and no verb of the shares"""
    _, warnings = syntax_group(Analysis("Ella es médica."))
    base = "but auxiliaries and copulas"
    assert (
        f"Undefined on this text: verb_valency - the text has no finite verbs {base}" in warnings
    )
    assert (
        f"Undefined on this text: p_passive, noun_verb_ratio - the text has no verbs {base}"
        in warnings
    )


def test_syntax_no_punctuation(semillas):
    """Without punctuation the whole text is one sentence, and the statistics by its length grow with it"""
    assert all(item.startswith("Undefined") for item in syntax_group(Analysis(semillas))[1])
    stats, warnings = syntax_group(Analysis(" ".join(re.findall(r"\w+", semillas))))
    assert warnings[0].startswith("The sentences have more than 100 words on average")
    names = {"mean_dependency_distance", "tree_depth", "mean_t_unit_len"}
    names |= {"words_before_root", "p_complex_sents", "syntax_similarity"}
    names |= {name for name in stats if name.endswith("_per_sent")}
    assert names < set(warnings[0].names) < set(stats)
    assert not {"p_passive", "noun_verb_ratio", "max_de_chain_len"} & set(warnings[0].names)
