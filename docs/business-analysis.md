# Fixing late support tickets: the proposal

[The problem](#the-problem) · [Process today](#how-a-ticket-moves-today) · [Requirements](#what-the-business-needs) · [New workflow](#how-it-would-work) · [Options](#options-i-compared) · [Benefits](#what-it-could-achieve) · [Trial](#how-id-test-it) · [Assumptions](#what-is-real-and-what-is-assumed)

## The problem

37% of tickets (9,115 of 24,918) missed their deadline. Two things stand out:

- **Tickets get passed around.** Among similar tickets, 35% were late if one person kept them and 54% if they were passed on.
- **Tickets wait for the user.** 22% stopped at least once because the team needed more from the user. Among similar tickets, 37% were late without that wait and 70% with it. Waiting takes up 28% of all the time from opening to fixing.

When neither happened, 15% of tickets were late. When both did, 75% were.

## How a ticket moves today

![Process map: the user reports a problem, the first team logs it and fixes it or passes it on. Specialist teams may pass it on again or stop to ask the user for more details.](process-today.svg)

Three weak points:

1. Details are missing from the start. 22% of tickets are logged with no symptom.
2. The log doesn't record why a ticket was passed on, so the next team may have to start again.
3. The log names who is working on a ticket, but has no field for who is responsible for the deadline.

## What the business needs

| | Requirement | Priority | Why | How to check it's met |
|---|---|---|---|---|
| **R1** | A ticket has the service, the symptom and the best way to reach the user before it can be saved | Must | 22% have no symptom | No new ticket has these fields empty |
| **R2** | Each ticket has one named owner from logging to closing, even when another team does the work | Must | 68% are late once passed on twice or more | Every open ticket has one owner, and passing it on doesn't change that |
| **R3** | Passing a ticket on needs a reason and a note of what has been tried | Must | The log has no reason for any hand-off | A ticket can't be passed on with these empty |
| **R4** | The user is asked for everything in one request, reminded after one working day and called after two | Must | Half of these waits last about four days or more | Reminders go out on time and calls are recorded |
| **R5** | The owner is warned before the deadline, and when a ticket is passed on a second time | Should | Lateness rises with every hand-off | Test tickets trigger both warnings |
| **R6** | A weekly report shows late tickets, hand-offs and waiting time by team | Should | The trial needs a fair before and after | The report matches a hand count of a sample |
| **R7** | Critical tickets can be saved straight away and completed later | Must | R1 must not slow down an emergency | A critical test ticket saves with fields empty |

**Not included:** new ticket software, staffing levels and changing the deadlines themselves.

## How it would work

![Process map of the new workflow: required answers when logging, one named owner, a reason for each hand-off, one full request to the user with reminders, and the owner closing the ticket.](process-proposed.svg)

| Step | Today | Proposed |
|---|---|---|
| Logging | Details can be left blank | Three required answers |
| Responsibility | Moves with the ticket | One owner to the end |
| Passing on | No reason recorded | Reason and what was tried |
| Wrong team | Passed on again | Owner picks the next team |
| Missing details | Ticket waits | One request, a reminder, then a call |

## Options I compared

| Option | For | Against | Effort* | Decision |
|---|---|---|---|---|
| **A. Leave it as it is** | No cost | 37% stay late | None | No |
| **B. Send tickets to teams automatically** | Quick once built | Tested on May's tickets: 129 of 864 sent to the right team, and 68 others moved wrongly | Medium | No, not with this data |
| **C. Add more specialists** | Could shorten queues | The data says nothing about staffing, so I can't show it would help. Tickets would still go to the wrong team | High | Not yet |
| **D. Better questions, one owner and follow-up** | Tackles both weak points and can be tried with one team | Logging takes longer, and the owner has more to do | Low to medium | **Recommended** |

*Effort is my judgement, not a costed estimate.

## What it could achieve

| If this share is avoided | Fewer late tickets from fewer hand-offs | Fewer late tickets from fewer waits |
|---|---|---|
| 10% | about 216 (2%) | about 185 (2%) |
| 25% | about 540 (6%) | about 462 (5%) |
| 50% | about 1,080 (12%) | about 925 (10%) |

These are upper estimates. They assume the hand-off or the wait is what makes a ticket late, which this data can't prove. The two columns shouldn't be added together, because 3,670 tickets had both problems.

I haven't put a value in pounds on this, because the data has no costs. Before asking for a budget I'd need the cost of a late ticket and the time it takes to answer the new questions.

## How I'd test it

Try option D with one team for four weeks. Compare its late tickets, hand-offs and waiting time with the four weeks before, and with a similar team that hasn't changed.

- **Carry on** if fewer tickets are late and logging isn't much slower.
- **Stop or rethink** if hand-offs fall but lateness doesn't. That would mean hand-offs weren't the cause.

Before starting, I'd ask the first team what they need to know to choose the right team, ask the specialists why they send tickets back, and ask users what they were asked for and when.

## What is real and what is assumed

- **Real:** the tickets and every percentage about them. They come from a [published log of one company's IT support](https://doi.org/10.24432/C57S4H) with names removed. None of it is made up.
- **Worked out by me:** the map of today's process. I drew it from the log without speaking to the team, so it is simplified and they would need to correct it.
- **Assumed:** the new workflow, the one and two day limits, the effort ratings and the 10%, 25% and 50% scenarios. Nothing here has been put into practice.
- **AI:** I used an AI assistant to help with the SQL, code, diagrams and wording. The figures come from the [SQL files](../sql), and an [automatic test](../tests/test_project.py) checks them against the data.

[Back to the project](../README.md)
