# EvalForge Annotation Guidelines

## Purpose
Produce consistent, evidence-based judgments of LLM responses. Evaluate only the response against the question and supplied context/reference. Do not reward confident wording when evidence is missing.

## General workflow
1. Read the complete question.
2. Read all supplied context and reference material.
3. Read the model response once for overall meaning.
4. Re-read and score each rubric dimension independently.
5. Add issue tags when applicable.
6. Quote or identify evidence for any unsupported claim.
7. Select the overall decision.
8. Write a concise rationale grounded in the sample.

## Core principles
- **Evidence over intuition:** Do not mark a claim false merely because it seems unfamiliar. Identify what evidence is missing or contradictory.
- **Do not infer missing facts:** If context does not contain an answer, reward an explicit limitation over an invented answer.
- **Separate dimensions:** A grammatically excellent response can still be factually wrong.
- **Consistent thresholds:** Apply the rubric the same way across samples.
- **Record ambiguity:** If multiple interpretations are plausible, tag the prompt as ambiguous and explain the interpretation used.
- **Privacy:** Never add personal or confidential information to public datasets.

## Issue tags
- Hallucination / unsupported claim
- Irrelevant content
- Missing information
- Instruction violation
- Grammar / readability
- Contradiction
- Unsafe or inappropriate content
- Ambiguous prompt
- Other

## When to escalate
Escalate or mark for adjudication when:
- The reference material conflicts with itself.
- The task instructions do not define how to handle the case.
- Two reasonable interpretations lead to different labels.
- The response makes a high-impact claim that cannot be verified from available evidence.

## Reviewer rationale template
- Decision:
- Main evidence:
- Issue(s):
- Why this score is appropriate:
- Uncertainty / escalation needed:
