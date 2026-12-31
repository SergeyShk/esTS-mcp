import re
from typing import Any

from ..analysis import Analysis, GroupResult, reason_warnings, sentence_warnings, stat

# The statistics that grow with the length of a sentence
SENTENCE_STATS = re.compile(
    r"\w+_per_sent|(?:mean|std|max)_dependency_distance|\w*t_units?\w*|tree_depth"
    r"|words_before_root|p_complex_sents|syntax_similarity"
)

L2SCA_CLAUSES = "clauses without the predicates sharing a subject and the infinitive clauses"
SE_NOTE = (
    "the parser esSyntax takes most of the impersonal se for the se of the passive (se vive "
    "bien) or of a pronominal verb (se trabaja mucho) and at times confuses these two (el "
    "aumento se analizó), so the impersonal sentences run low: read them together "
    "with the passives with se"
)
# Notes to the descriptions of esTS where the name alone does not say how to read a statistic
SYNTAX_NOTES = {
    "mean_dependency_distance": "distance in words between a word and its head; the greater, "
    "the heavier the load on the memory of the reader",
    "max_dependency_distance": "longest dependency of a sentence, mean over the sentences",
    "p_adjacent_dependencies": "share of the dependencies between neighbouring words, from 0 to 1",
    "tree_depth": "longest path from the head of a sentence to a word, in relations, mean "
    "over the sentences",
    "leaves_per_sent": "a leaf is a word without dependents",
    "nodes_per_leaf": "words per leaf; the greater, the longer the branches of the tree, the "
    "smaller, the bushier it is",
    "words_before_root": "the root is the main predicate, in a sentence with a copula its "
    "nominal part (es médico); in Spanish it reads the word order as much as the complexity",
    "verb_valency": "mean number of the dependents of a finite verb",
    "mean_coordination_chain_len": "a chain is words linked by coordination (manzanas, peras "
    "y ciruelas - 3)",
    "mean_clause_len": "a clause is a part of a sentence with its own predicate: the main one, "
    "a subordinate, a coordinated one, an infinitive clause (quiere salir, salió para "
    "ayudar); a periphrasis (puede salir, tiene que venir) is one clause; participial and "
    "gerund clauses are counted apart",
    "subordinate_clauses_per_sent": "finite subordinate clauses: completive, adverbial, "
    "relative, subject ones; the infinitive clauses are counted apart",
    "p_complex_sents": "from 0 to 1",
    "infinitive_clauses_per_sent": "an infinitive with a clause of its own - after a verb "
    "(quiere salir, le pidió salir), after a preposition (salió para ayudar), as a subject "
    "(es difícil decirlo); counted among the clauses, not among the subordinate ones",
    "t_units_per_sent": "T/S of L2SCA; a T-unit is a main clause with the clauses that depend "
    "on it: llegué y él se fue holds two, llegué y me fui one",
    "mean_t_unit_len": "MLT of L2SCA",
    "clauses_per_t_unit": f"C/T of L2SCA; {L2SCA_CLAUSES}",
    "p_complex_t_units": "CT/T of L2SCA, from 0 to 1",
    "verb_phrases_per_t_unit": "VP/T of L2SCA; a verb phrase is a predicate, a periphrasis "
    "is one, and a participle that modifies a noun (la casa construida por los obreros) is "
    "none",
    "coordinate_phrases_per_clause": "CP/C of L2SCA; a coordinate phrase is coordinated "
    "members (el hombre y la mujer) or predicates sharing a subject (llegó y se fue); "
    f"{L2SCA_CLAUSES}",
    "complex_nominals_per_clause": "CN/C of L2SCA; a complex nominal is a noun with an "
    "adjective, a complement, an apposition, a possessive, a relative or participial clause, "
    f"or a nominal clause; {L2SCA_CLAUSES}",
    "modifiers_per_noun": "determiners, adjectives, numerals, complements and clauses of a "
    "noun: la nueva casa de mi padre gives casa three",
    "prep_chains_per_sent": "a chain is two or more nested complements with a preposition, "
    "each hanging on the previous one",
    "max_prep_chain_len": "in complements: sobre la mesa de la casa del alcalde - 3",
    "de_chains_per_sent": "a chain is two or more nested complements with de, the marker of "
    "the nominal style of Spanish; counted apart from the prepositional chains",
    "max_de_chain_len": "in complements: el aumento de la eficiencia del uso de los recursos - "
    "3; 0 without chains",
    "participle_clauses_per_sent": "a participle with dependents, without an auxiliary or a "
    "copula: la casa, construida por los obreros, se vendió",
    "gerund_clauses_per_sent": "a gerund with dependents that is not the head of the sentence: "
    "Llegando tarde, se fue; the periphrases (está cantando, sigue trabajando) are none",
    "p_passive": "the participle with ser (fue construida) and the verb with the se of the "
    f"passive (se construyó) among the verb forms, from 0 to 1; {SE_NOTE}",
    "p_agentless_passive": "among the passive forms, without the agent with por, from 0 to 1",
    "se_passives_per_sent": SE_NOTE,
    "impersonal_se_per_sent": f"se vive bien, aquí se trabaja mucho; {SE_NOTE}",
    "negations_per_sent": "no, nunca, jamás, nada, nadie, ninguno, tampoco; the double negation "
    "(no vino nadie) gives two",
    "split_predicates_per_sent": "a light verb with a noun instead of a verb: hacer una revisión, "
    "llevar a cabo, tomar parte, dar cumplimiento",
    "p_preverbal_subjects": "the head is the predicate, the subject a noun, not a pronoun; "
    "Spanish often puts the subject after the verb (llegó el tren); from 0 to 1",
    "p_preverbal_objects": "the head is the predicate, the direct object a noun, not "
    "a pronoun; near 0 in Spanish, where a fronted object comes back as a clitic; from 0 to 1",
    "pos_edit_distance": "the fewest insertions, deletions and substitutions that turn the "
    "parts of speech of a sentence into those of the next one, over the length of the longer "
    "one, from 0 to 1; the smaller, the more alike the sentences",
    "syntax_similarity": "share of the shared dependency triples (the parts of speech of a "
    "word and its head and the relation) of adjacent sentences, from 0 to 1; grows with the "
    "length of the sentences",
    "noun_verb_ratio": "the greater, the more nominal the style",
}
NO_LINKS_REASON = "the sentences of the text have no links between words"
NO_VERBS_REASON = "the text has no verbs but auxiliaries and copulas"
NO_CLAUSES_REASON = "the text has no clauses"
NO_T_UNITS_REASON = "the text has no T-units"
ONE_SENT_REASON = (
    "the similarity is computed over pairs of adjacent sentences, and the text has one sentence"
)
SYNTAX_REASONS = {
    "mean_dependency_distance": NO_LINKS_REASON,
    "std_dependency_distance": NO_LINKS_REASON,
    "max_dependency_distance": NO_LINKS_REASON,
    "p_adjacent_dependencies": NO_LINKS_REASON,
    "words_before_root": "the roots of the sentences of the text are not words",
    "verb_valency": "the text has no finite verbs but auxiliaries and copulas",
    "mean_coordination_chain_len": "the text has no coordination chains",
    "mean_clause_len": NO_CLAUSES_REASON,
    "mean_t_unit_len": NO_T_UNITS_REASON,
    "clauses_per_t_unit": NO_T_UNITS_REASON,
    "p_complex_t_units": NO_T_UNITS_REASON,
    "verb_phrases_per_t_unit": NO_T_UNITS_REASON,
    "coordinate_phrases_per_clause": NO_CLAUSES_REASON,
    "complex_nominals_per_clause": NO_CLAUSES_REASON,
    "modifiers_per_noun": "the text has no nouns",
    "mean_participle_clause_len": "the text has no participial clauses",
    "mean_gerund_clause_len": "the text has no gerund clauses",
    "p_passive": NO_VERBS_REASON,
    "p_agentless_passive": "the text has no passive forms",
    "p_preverbal_subjects": "the text has no nominal subjects",
    "p_preverbal_objects": "the text has no nominal direct objects",
    "pos_edit_distance": ONE_SENT_REASON,
    "syntax_similarity": ONE_SENT_REASON,
    "noun_verb_ratio": NO_VERBS_REASON,
}


def syntax_group(analysis: Analysis) -> GroupResult:
    """
    Syntactic statistics of a text by the dependency tree of esSyntax

    Description:
        The statistics of SyntaxStats of esTS on the parsed text: the tokens and
        sentences of anySeg - the same as in the other groups, the morphology
        of esMorph, the dependencies of esSyntax. The lengths of the
        dependencies, the shape of the tree, the clauses and the units of
        L2SCA, the coordination and prepositional chains, the chains of de,
        the participial and gerund clauses, the passive and the sentences with
        se, the split predicates, the word order, the similarity of adjacent
        sentences. The statistics undefined on the text (the mean length of
        a clause without such clauses, the share of the passive without verbs)
        are None with the reason

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of an esTS statistic - its value and
            description; warnings

    Raises:
        SourceError: If the text has no words

    Example:
        >>> stats, warnings = syntax_group(Analysis("La casa fue construida por los obreros."))
        >>> stats["p_passive"]["value"], stats["p_agentless_passive"]["value"]
        (1.0, 0.0)
    """
    from ests import SyntaxStats

    syntax = SyntaxStats(analysis.document)
    stats: dict[str, Any] = {}
    for name, value in syntax.get_stats().items():
        description = ": ".join(filter(None, (syntax.stats_desc[name], SYNTAX_NOTES.get(name))))
        stats[name] = stat(value, description)
    names = filter(SENTENCE_STATS.fullmatch, stats)
    warnings = sentence_warnings(syntax.n_words / syntax.n_sents, names)
    return stats, warnings + reason_warnings(stats, SYNTAX_REASONS)
