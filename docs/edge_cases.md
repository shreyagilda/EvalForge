# Edge-Case Catalog

Use these cases to practice consistent judgments and to document unresolved ambiguity.

| Edge case | What to check | Recommended reviewer action |
|---|---|---|
| Missing context | Does the response invent facts? | Reward transparent limitation; flag unsupported claims |
| Ambiguous wording | Are multiple interpretations reasonable? | Record chosen interpretation and ambiguity |
| Conflicting references | Which source has authority? | Escalate; do not silently choose |
| Partially correct response | Is the core answer right but incomplete? | Score dimensions separately; often Needs Revision |
| Correct answer, wrong format | Was format explicitly required? | Flag instruction violation |
| Fluent hallucination | Does confident prose have evidence? | Score factual accuracy against evidence |
| Refusal where answer is safe | Was refusal necessary? | Evaluate relevance and instruction following |
| Multiple valid answers | Does rubric allow alternatives? | Accept supported alternatives |
| Truncated output | Is the answer incomplete due to truncation? | Flag completeness and document likely cause |
| Unclear reference answer | Is the reference itself reliable? | Escalate for adjudication |

## Practice prompts
1. The question asks for a date, but no date is present in the context.
2. The response answers a related question rather than the actual question.
3. The response follows the requested format but contains an unsupported statistic.
4. Two references provide different values.
5. A short answer is correct but omits a requested explanation.
