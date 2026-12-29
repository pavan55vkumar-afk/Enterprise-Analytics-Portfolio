# Support ticket monitor

A small app that shows a support team which tickets are about to miss their deadline, while there is still time to do something about it.

**[Open the app](https://enterprise-analytics-portfolio-nsbdpzsq8qyra3tqxs7swa.streamlit.app/)** (it sleeps when nobody uses it, so it may need a minute to wake up)

![The ticket queue, with tickets that can still be saved at the top](docs/queue.png)

## The problem

I've worked in customer support. Most reports tell you how many tickets were late last week, which is too late to help anyone. They also give one overall score, so you can't see which type of ticket is causing the trouble.

## What it does

- Lists open tickets that have used 75% of their target time. Ones that can still be saved come first.
- Writes a reply to the customer. AI can draft it if you add a Gemini key, but a person always checks it and nothing is sent from the app.
- Shows which type of ticket runs late most often.

## What I changed after the first version

- **Removed the email sending.** It asked for a Gmail password on a public page, which is a bad idea.
- **Fixed the data.** The app and the analysis used two different sets of tickets, so their numbers didn't match. Now there is one.
- **Tested the 75% warning** instead of assuming it was right.

## What it showed

- Delivery issues were 18% of tickets but 46% of the late ones, so that is where to start.
- Warning at 50% flags more than half of all tickets, which people would soon ignore. At 90%, most flagged tickets really do end up late, but there is little time left. 75% is a fair middle.

The tickets are made up by [`generate_tickets.py`](generate_tickets.py), and I built the delivery problem into them. So this shows how the tool works, not results from a real company.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

Built with Python, pandas and Streamlit.
