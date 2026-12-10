# Problem relationships

Edges are directed from source to target. requires means source needs target as a prerequisite; enables means source could help target; related means a noncausal association (store once in lexical order). Evidence must concern the specific relationship, not merely either problem. Hypotheses may be stored separately in notes, never as verified edges. Cycles in requires are rejected pending decomposition; feedback loops may be represented by enables. No inferred transitive relationships are asserted as facts.

Each edge contains source, target, relation, rationale, evidence_ids. Unknown links are absent, not negative findings. Export graph using scripts/research.py graph (Graphviz DOT). Only explicitly recorded edges are exported.
