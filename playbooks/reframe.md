# Playbook: Reframe (`reframe`)

Use on demand to teach expert domain vocabulary grounded in the operator's real code/files and rewrite their problem statement.

## Protocol
1. **Start from real files/code/description** (never a vague summary).
2. **Disambiguate first:** if the description could name 2-3 distinct problems, list each candidate with its exact term and the concrete diagnostic sign ("the sign that tells them apart"). Pick the most likely one and justify why.
3. **8 to 12 expert terms**, ranked by architectural impact (how much each changes what gets built). For each term give:
   - Term + plain 1-sentence meaning.
   - The exact part of the operator's code/description it names.
   - Diagnostic sign separating it from near-synonyms.
   - One real project, paper, or system using it that way with a verified link (open/check every link; cut any citation you cannot confirm).
   - One concrete prompt/ask it unlocks for a coding agent.
4. **2 to 3 neighboring fields** that solved the same structural problem under different names: what carries over, where the analogy breaks, and which convergent terms reappear.
5. **Blind spots:** name 2-3 constraints the operator did not mention but must handle.
6. **Before -> After rewrite:** rewrite the operator's original problem statement using the new expert vocabulary. Zero padding.
7. **Optional glossary export:** when a concept recurs across projects, export it to your team's structured glossary schema (`id`, `term`, `subtitle`, `category`, `plain`, `problem`, `analogy {field, carries, breaks}`, `realWorld`, `watchOut`, `agentPrompt`).
