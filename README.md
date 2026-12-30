# Why are support tickets late?

I used to work in customer support, so I wanted to know what really makes tickets late. I looked at 24,918 real IT support tickets to find out.

**[See the results](https://enterprise-analytics-portfolio-nsbdpzsq8qyra3tqxs7swa.streamlit.app/)** (if it's asleep, press the blue button and give it a minute)

![Tickets never passed on are late 22% of the time. Tickets passed on five or more times are late 86% of the time.](docs/chart.png)

## What I found

- **Passing tickets around goes with lateness.** 22% of tickets that stayed with one person were late. For tickets passed on five or more times, it was 86%.
- **It isn't only because those tickets are harder.** Among similar tickets, 35% were late if kept and 54% if passed on.
- **Almost half of it starts with one team,** usually within an hour of the ticket arriving.
- **Waiting for the user goes with lateness too.** 22% of tickets stopped to ask the user for more. Among similar tickets, 70% of those were late, against 37% of the rest.

## What I'd change

![The proposed workflow: required answers when logging, one named owner, a reason for each hand-off, and one full request to the user with reminders.](docs/process-proposed.svg)

Ask better questions when a ticket is logged, give each ticket one owner, and chase missing details quickly. I'd trial it with one team for four weeks.

If a quarter fewer tickets were passed on, there could be about 540 fewer late ones (6%). That's a rough upper estimate, because this data can't prove that passing tickets on is what makes them late.

**[Read the full proposal](docs/business-analysis.md)**, or go straight to:

- [Process map of how it works today](docs/business-analysis.md#how-a-ticket-moves-today)
- [Business requirements](docs/business-analysis.md#what-the-business-needs)
- [Proposed workflow](docs/business-analysis.md#how-it-would-work)
- [Options compared](docs/business-analysis.md#options-i-compared), including automatic routing, which I tested and dropped
- [Expected benefits](docs/business-analysis.md#what-it-could-achieve)

## How it's built

The analysis is nine short [SQL files](sql), run with DuckDB. They turn a log of 141,712 updates into one row per ticket and answer one question each. Python and Streamlit show the results.

```
pip install -r requirements.txt
streamlit run app.py
```

## Data

Amaral, Fantinato and Peres (2018), [Incident management process enriched event log](https://doi.org/10.24432/C57S4H), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It covers one company, mostly March to May 2016. I kept the columns I needed and turned the updates into one row per ticket. The tickets are real. The new workflow and its benefits are my proposal, and nobody has put it into practice.

I used an AI assistant to help with the SQL, code, diagrams and wording. Automatic tests check the figures against the data.
