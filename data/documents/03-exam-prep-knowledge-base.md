# Exam-Prep Knowledge Base Notes

These original notes describe exam-prep concepts used while building CPP Mastermind, a study aid for certification preparation. They cover study method and knowledge-base design. They do not reproduce proprietary exam questions.

## Purpose of a study knowledge base

A certification study aid is useful when it helps a learner understand a domain, retrieve the right idea at the right time, and practice explaining that idea in their own words. CPP Mastermind is treated here as a knowledge-base product: source notes are organized, searchable, and reused for review. The notes in this repository follow the same idea. They are original explanations that a retrieval system can cite.

A knowledge base should distinguish three kinds of material:

- Source notes that explain a concept.
- Original practice prompts written by the study author.
- Learner notes that capture mistakes and remaining questions.

Mixing those kinds of material makes it hard to know whether an answer came from a trusted note or from an unverified guess.

## Domain mapping

Exam preparation starts with a domain map. Each domain is broken into topics, and each topic is linked to source notes. For security management, a domain map might include risk assessment, policy, protective measures, incident response, and program review. For cloud governance, it might include shared responsibility, identity, logging, data protection, and cost ownership.

A domain map helps a learner see gaps. If a topic has no source note, the study plan should add a note before adding more practice. If a topic has notes but the learner cannot explain it without looking, the next session should use active recall rather than rereading.

## Retrieval practice and spacing

Rereading creates familiarity. Retrieval practice asks the learner to recall an idea before checking the note. Spacing returns to a topic after a delay so that recall is tested after some forgetting has occurred.

A simple study loop used when designing CPP Mastermind-style review is:

1. Read a short source note.
2. Close the note and write or speak the main points.
3. Compare the recall with the source and mark missing points.
4. Revisit missed points after a delay.
5. Mix related topics so the learner must choose which concept applies.

This loop works with flash prompts, short oral explanations, or questions generated from the learner's own notes. The prompts should be original. Copying live exam items is both unreliable as a study method and inappropriate for a public knowledge base.

## Grounded answers and citations

When a study tool answers a question, the answer should stay grounded in the knowledge base. Retrieval-augmented generation does this by finding relevant passages first, then composing an answer that cites those passages. If the notes do not contain the answer, the tool should say so rather than inventing a confident explanation.

Citations help the learner inspect the source. A useful citation names the document, the section, and the passage that supported the answer. Relevance scores help the learner see which passages the retriever considered strongest.

## Feedback while building a study product

Building CPP Mastermind highlighted a practical design constraint: learners need to see why an answer was produced. Showing retrieved chunks, scores, and a grounded answer makes the system inspectable. It also makes errors easier to diagnose. If the wrong passage is retrieved, the fix may be better notes, better chunking, or a clearer query. If the right passage is retrieved but the answer drifts, the synthesis step needs tighter grounding rules.

Study content should stay original. Notes can teach concepts such as least privilege, shared responsibility, or spaced review. They should not claim outcomes, user counts, or exam results that have not been documented.

## How to use these notes with the demo

Ask a question in ordinary language about a concept from the security or cloud notes. Inspect the retrieved passages and scores. Then read the grounded answer and check that each claim can be traced to a cited note. If a question falls outside the knowledge base, the expected result is a clear statement that the notes do not cover it.
