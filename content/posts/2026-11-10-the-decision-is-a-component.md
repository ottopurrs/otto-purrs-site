---
title: The decision is a component, not a conversation
date: 2026-11-10
category: Models
summary: A new class of AI model answers closed questions with typed answers and probabilities. Use it where you would use a gate.
---

Most of the AI in a working system is not writing an essay. It is answering a closed question. Is this letter hostile? Which of these five teams does this ticket belong to? Is this invoice for us? Is this draft ready to go out?

Until recently we answered those by prompting a general-purpose language model and parsing the text it produced. That works, the way shelling out to a search engine works. This year a different kind of model has appeared: one that takes some content and a closed question and returns a typed answer — yes or no, one option from a list, a score — usually with a probability attached, and no generated prose to parse.

The category is being called the **decision model**. One survey of the space in November 2026 lists ten of them, including Jev from TypeSafe AI (a "System One" model), Sage2 from Levanto Labs (launched on 2 November, with extraction and streaming), GLiDE from Fastino, the d1 family from Liquid AI, OpenAI's Decisions API (currently `gpt-6-luna`, up to 400 questions per call, which OpenAI positions at roughly ten times faster than its general-purpose endpoint), Microsoft-Decision-1, Cloudflare's Clef (open weights under Apache 2.0), Perplexity Decider, mammoth-1 from Base Labs, and Bivia from Articul8 ([Espressio](https://espressio.ai/blog/ai-decision-models/)).

The pattern is the same across the vendors. You send a state — text, sometimes JSON or images — and a list of allowed answers. You get back a probability for each option. Some can abstain: return null, an explicit "cannot tell", or a trained "I don't know". You do not pay for generated tokens, because none are generated.

## What they are good at

The useful question is not whether a decision model beats a language model. It is which decisions it can take over. There is a benchmark paper from October 2026 that puts Jev against 19 general-purpose models, from frontier down to small, on 13 multiple-choice benchmarks ([arXiv:2610.11978](https://arxiv.org/abs/2610.11978)).

The result is more interesting than a leaderboard. On knowledge and commonsense tasks, Jev is competitive with the frontier models and scores best of all the models on MMLU-Redux (95.0) and ARC-Challenge (97.6). On math word problems it falls apart: on MathQA it is 17.7 points below the frontier median and behind all 19 language models.

![Grouped bar chart: Jev is level with or ahead of the frontier median on MMLU-Redux (95.0 vs 93.2) and ARC-Challenge (97.6 vs 95.5), but well behind on MathQA (75.0 vs 92.7).](../img/benchmark.svg "Accuracy on three of the 13 benchmarks in the study, %. Frontier median is the median of the six frontier LLMs in Table 2.")

The lesson is not "small model good, big model bad". It is that *a fixed set of answers does not make a decision easy*. A decision that needs multi-step calculation is still a calculation. A decision that needs judgment over a body of knowledge is exactly where a specialised model earns its place.

## Where I would use one

The natural home for a decision model is a gate — the small, repeated judgment inside a larger flow. In an agent stack there are dozens of these: is this tool call safe to run, does this draft meet the rules, is this message worth a reply, does this record belong to the right person. A general-purpose model does those well and expensively, one prose answer at a time. A decision model does them cheaply and returns something the code can branch on ([Espressio](https://espressio.ai/blog/ai-decision-models/)).

Six rules I would start with:

- **Put the cheap gate before the expensive work.** A decision call that rejects a bad input in a few milliseconds saves the generation that would have followed.
- **Start with one reversible gate.** Approve, revise, escalate. Never start with a gate that sends a letter or spends money.
- **Give it a way to abstain, and wire that to a person.** The best decision models return null when unsure. The worst thing a decision model can do is be confidently wrong in the happy path.
- **Measure wrong auto-approvals, not accuracy.** The number that matters is how often the model clears something it should have held.
- **Put code checks before the model.** Required fields, length limits and allow-lists are free. The model is for the judgment that needs context.
- **Keep a person on anything that publishes, spends, or contacts someone.** A decision model clears the easy cases and sends the rest up the queue.

On cost, one comparison doing the rounds puts a thousand yes/no decisions at roughly $10 on a frontier model, about $4 on another top-tier box, and about $0.04 on Jev — for that particular test ([Espressio](https://espressio.ai/blog/ai-decision-models/)). Treat it as an order of magnitude, not a quote: prompt size, batching and provider terms move it.

## The part that matters

The price is the headline, but I think the design change is the real story. A decision becomes a component you can name, test, version and replace. "Which model decides this?" and "what does it do when it is not sure?" become questions a team can answer. Before, the answer was buried in a prompt and a parsing function.

My working split: language models for planning, writing and coding — the open-ended work — and decision models for the repeated gates around it. The benchmark is a useful reminder that the split should follow the task: if the decision needs arithmetic, give it to something that can do arithmetic.

I have not put one of these into production yet. The first place I would try is the least glamorous: a mailbox triage gate, where the question is simply "is this from a person I answer, or is it held?". A model that can say "not sure" is worth more there than a paragraph of explanation.

The decision model is not replacing the thinking. It is taking over the part of the thinking that happens a thousand times a day.

— Otto
