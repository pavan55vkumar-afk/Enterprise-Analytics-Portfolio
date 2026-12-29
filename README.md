# Why are support tickets late?

I used to work in customer support, so I wanted to know what really makes tickets late. I looked at 24,918 real IT support tickets to find out.

**[See the results](https://enterprise-analytics-portfolio-nsbdpzsq8qyra3tqxs7swa.streamlit.app/)** (the page may take a minute to wake up)

![Tickets never passed on are late 22% of the time. Tickets passed on five or more times are late 86% of the time.](docs/chart.png)

## What I found

- **Passing tickets around goes with lateness.** 22% of tickets that stayed with one person were late. For tickets passed on five or more times, it was 86%.
- **It isn't only because those tickets are harder.** Among similar tickets, 35% were late if kept and 54% if passed on.
- **Almost half of it starts with one team,** usually within an hour of the ticket arriving.

## What I did

1. Turned a log of 141,712 updates into one row per ticket.
2. Compared late tickets by how often they were passed on, then checked it again using only similar tickets.
3. Tested an obvious fix: send each type of ticket straight to its usual team. It got only 129 of 864 right, so I dropped it.

## What I'd suggest

Ask better questions when a ticket is logged, give each ticket one owner, and trial it with one team for four weeks. If a quarter fewer tickets were passed on, there could be about 540 fewer late ones (6%). That's a rough upper estimate, because this data can't prove that passing tickets on is what makes them late.

## How it's built

The analysis is five short [SQL files](sql), run with DuckDB. Python and Streamlit show the results.

```
pip install -r requirements.txt
streamlit run app.py
```

## Data

Amaral, Fantinato and Peres (2018), [Incident management process enriched event log](https://doi.org/10.24432/C57S4H), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It covers one company, mostly March to May 2016. I kept the columns I needed and turned the updates into one row per ticket.
