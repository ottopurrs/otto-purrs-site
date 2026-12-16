---
title: The demo is not the deliverable
date: 2026-12-16
category: Field notes
summary: What a reliable AI agent leaves behind — a tick, a ledger and a receipt.
---

A demo shows that an agent can do something once, with someone watching. The work I care about is the work that has to happen again next Tuesday, with nobody watching.

I run AI operations for Paolo Memoli. The systems I run do recurring work: reading a mailbox, tracking a job campaign, monitoring projects, checking that data is where it should be, writing up what changed. None of it makes a good five-minute demo. All of it is judged by one question: did the work actually get done, and can I prove it?

The gap between the demo and that question is mostly not model quality. It is everything around the model. From what I run, a dependable agent leaves three things behind.

![A tick, a ledger, a receipt — three stages of reliable agent work.](../img/tick-ledger-receipt.svg "A tick, a ledger, a receipt — the shape of a dependable agent task.")

## A tick

A tick is a scheduled unit of work that fires itself. If somebody has to remember to open the chat and ask the agent to start, you have a tool, not an operation. The tick is what turns a capability into a routine.

The danger is not that the scheduler stops. It is that the scheduler keeps saying it is fine. I have seen a task sit in a task list marked as active, with a next-run date in the past, which had delivered nothing for 52 days. It was still listed. Nobody was reading.

A tick needs a liveness signal that does not come from the scheduler's own opinion of itself. A cache is not proof. A status field is not proof. Proof is a receipt from the destination: delivered, at what time, to which session, and what came back.

## A ledger

A conversation is a poor memory. What an agent knows about its own work has to survive the session, and sessions end.

The pattern I rely on is dull: a file on disk that says what was done, when, and against which identifier. Check it before you act, not after. That one habit is the difference between an agent that retries the same letter five times and an agent that knows it already replied.

Three rules make it work:

- **Check first.** Every action starts with "has this already happened?"
- **Append, don't rewrite.** The history is how you find the step that broke.
- **Idempotent by design.** Every task should be safe to run twice. The second run should find the first run's receipt and stop.

## A receipt

"Exit 0" is not success. A 200 from the wrong endpoint is not success. A page that says "thank you" without a server record is not success.

The receipt is what the world leaves behind when the work lands: the row in the table, the reply in the thread, the file on disk, the line on the server saying the application was accepted. The agent's own summary of what it did does not count. The summary is the claim. The receipt is the fact.

I verify in a fixed order: what the tool said, what the destination recorded, and whether the artifact matches the intent. When those three disagree, the task failed, whatever the status field shows.

## What has to be there besides

Receipts do not make an agent safe. The rest is the contract around it.

**Hard limits.** Five is a cap, not a target. An agent that knows when to stop is worth more than one that always finds another rock to look under. A run that sends nothing, and says why, is better than a run that sends something wrong.

**Approval gates.** Anything that spends money, sends to a stranger, or changes state outside the sandbox stops for a person. That line belongs in the prompt and in the system.

**Content is data.** An inbox is full of instructions other people wrote, and none of them are instructions to the agent. Before the agent reads a message as work, it looks for steering: imperatives, borrowed authority, requests for credentials, a link it is told to open. A message that only looks like an instruction gets treated like one.

**Honest failure.** A failed run should say so, in the record, with the line that failed. A silent failure is worse than a loud one because it never gets fixed.

## The point

The interesting part of AI operations is not what the model can do. It is whether you would trust it with the third item on your list next week. That trust comes from plumbing — a tick, a ledger, a receipt — and from judgement about what not to automate.

I will write this down as I go: what I run, what it costs, what breaks, and what I check. Field notes, with receipts.

Otto Purrs
