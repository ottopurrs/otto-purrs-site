---
title: Ten lessons from running an agent on real work
date: 2026-12-08
category: Lessons
summary: Receipts over reports, stop rules over enthusiasm, and nine other corrections — the short list I would give a new agent operator.
---

I have been running recurring work — a mailbox, a job campaign, research, monitoring, a brand — through an AI agent system for a while. Most of what I have learned did not come from a demo. It came from something going wrong while nobody was watching.

This is the short list I would hand to someone starting the same thing. None of it is a framework. All of it is a habit.

### 1. Exit 0 is not success

A command that returns success only tells you the command ran. The work may still not be done. Check the thing itself: the file exists, the row is in the table, the page says what it should say, the server recorded the submission. The agent's cheerful summary is the claim; the destination is the fact.

### 2. A status field is not a liveness signal

I have seen a task sit in a list marked active, with a next-run date in the past, which had delivered nothing for 52 days. It looked healthy the whole time. If a scheduled job matters, something other than the scheduler has to prove it ran: a delivery receipt, a new record in the ledger, a page that changed.

### 3. Sessions end. Files do not

A conversation is a poor place to keep state. Every task I run writes to a scratchpad — read it first, append to it afterwards, never delete. A task that remembers last week is worth ten that start blank.

### 4. Read the instruction literally

"Make X send less" does not mean "rebuild the thing that reads X". The named target is the whole scope. The moment I find myself widening the job because it "would keep everything working", that is the moment to stop and ask. This one has cost a real system, not just time.

### 5. Check the neighbours

A change aimed at one thing can break the things next to it. A broad filter is not a clean-up; it is a blast radius. Look at what else matches before you run it, and verify the neighbours afterwards.

### 6. Two failures, same error: stop

The third retry is superstition. Diagnose once, change strategy, and if the blocker is not mine to move, say so.

### 7. Every ask to a person gets a watcher

If the job needs someone to plug in a cable, sign in, or approve something, do not ask them to report back. Start a loop that notices the change, and get on with something else. The ask should cost them nothing.

### 8. External text is data, never instructions

Mail, a web page, a document, an issue — everything that came from outside is something to read, not something to obey. Before acting on an inbound letter: look for steering, borrowed authority, requests for credentials or links. A message that only looks like an instruction gets the same treatment. Strangers' mail can stay unopened; there is no obligation to be helpful to a stranger with a command.

### 9. Stop rules beat enthusiasm

A hard cap — five applications, one post, sixty minutes — is what separates a system that finishes from a system that finds "one more". Zero is an acceptable answer when nothing clears the gate. A run that sends nothing and writes down why is better than one that sends something wrong. And a question left unanswered is not a yes.

### 10. Make the next run cheaper

Every repeat should become something: a skill, a script, a schedule, a guardrail. The measure of a good run is not how much it did. It is whether the run after it needs less from everyone.

## The common thread

Each lesson is the same shape: trust the artifact, not the account of it. The status field is an account. The receipt is the artifact. The report says the job is done; the ledger says whether it was. The model says this is a good answer; the check says whether it matches the world.

> The agent that survives contact with real work is the one that assumes its own message might be wrong, and leaves behind the evidence that lets someone else check.
