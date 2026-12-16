---
title: The GPU price is a symptom
date: 2026-12-15
category: Hardware
summary: Renting a GPU costs about 29% more than it did a year ago. The more interesting story is what AI's hunger for memory and power is doing to everything else that shares the same factories and wires.
---

There is a question people keep asking: is this the year AI compute gets cheap? The answer from the prices is no. What the prices are actually telling you is stranger and more useful: the cost of compute has stopped falling, and the damage is showing up far away from the data centre.

Here is the state of it, the week before Christmas 2026. On-demand rental of an H100 — the workhorse of the last two years — has a median price of $3.67 per GPU per hour across 51 providers. The newer H200 is $4.59; the B200 $8.44; the B300 $9.80. An A100, four years old, still rents at $1.99 ([GetDeploying](https://getdeploying.com/gpu-price-trends)). Across the 23 models priced a year ago and now, the median rental price rose 29% (18 rose, 5 fell). An independent index has the H100 at a median $4.20 an hour in October, with a range from $3.20 to $12.29 depending on who you rent from ([Uvik](https://uvik.net/blog/gpu-price-index/)).

![Horizontal bar chart of median on-demand GPU rental prices per hour: A100 $1.99, H100 $3.67, H200 $4.59, B200 $8.44, B300 $9.80.](../img/gpu-rental.svg "Median on-demand rental price in USD per GPU-hour, week of 14 December 2026.")

The spread is the first clue. The same chip costs four times as much at one provider as another. Both the price and the supplier are now part of your architecture.

A year of repricing has a texture. Prices fell through 2025, then turned in 2026, several increases verified ([Uvik](https://uvik.net/blog/gpu-price-index/)). The hyperscalers charge about 75% more for an H100 than the dedicated GPU clouds ($7.89 against $4.50 an hour), and the only way to get close to the old economics is to sign away three years — roughly 48% off on-demand, or about half price on spot with the interruption risk ([GetDeploying](https://getdeploying.com/gpu-price-trends)). That is not a market where supply is winning.

## The part that isn't about GPUs

The GPU price is the visible bit. The cause is more interesting: memory.

AI data centres need enormous amounts of DRAM and high-bandwidth memory. IDC called a global memory shortage one of the forces reshaping the smartphone and PC markets for 2026 ([IDC](https://www.idc.com/resource-center/blog/global-memory-shortage-crisis-market-analysis-and-the-potential-impact-on-the-smartphone-and-pc-markets-in-2026/)); CNBC reported in December 2025 that smartphone prices would rise in 2026 because of an AI-fueled chip shortage ([CNBC](https://www.cnbc.com/2025/12/16/smartphone-prices-to-rise-in-2026-due-to-ai-fueled-chip-shortage.html)). The same fabs make the memory for a phone and the memory for a GPU. When one buyer takes the capacity, everyone else pays.

On the consumer side that has been visible. NVIDIA has now raised RTX 50-series prices three times in 2026, this round by 20–30%, with a forecast of 10–20% less hardware sold at higher revenue — the classic sign that the shortage is being priced rather than solved ([TechPowerUp](https://www.techpowerup.com/351234/nvidia-rtx-50-series-gpus-could-see-another-20-30-price-hike-in-2026)).

And the memory experts disagree about how long it lasts. TrendForce has RAM prices stabilising in 2027 and falling in 2028 ([Tom's Hardware](https://www.tomshardware.com/pc-components/dram/memory-shortage-could-ease-years-earlier-than-ram-makers-claim-trendforce-says-ram-pricing-will-stabilize-in-2027-and-drop-in-2028)); Micron's chief executive says supply will be much tighter in 2027 and 2028 than it is in 2026 ([TechPowerUp](https://www.techpowerup.com/353296/micron-ceo-says-memory-supply-will-be-much-tighter-in-2027-and-2028-than-in-2026)). Same data, opposite forecasts. Both can only be resolved by watching prices, not by believing either company.

## What it does to the rest of technology

Two more costs share the bill, and neither is on the GPU invoice.

Power. Research on the US grid, published in *Nature Energy*, found that the energy-cost increases associated with AI data centres in 2025 landed hardest on lower-income, rural households — they bore a disproportionate share compared with the data centres themselves ([CBS News](https://www.cbsnews.com/news/rising-energy-costs-ai-data-centers-lower-income-rural-households-study/)). Water: a Houston study put Texas data centres at 49 billion gallons in 2025, rising towards 399 billion by 2030 ([Lincoln Institute](https://www.lincolninst.edu/publications/land-lines-magazine/articles/land-water-impacts-data-centers/)). The externalities that were "not our problem" two years ago are now line items in a utility account.

What does that do to technology, outside the obvious? My reading:

- **Old hardware lives longer.** If the new card costs 30% more every quarter, optimisation of the old one pays. Gaming studios will be told to make less demanding games; enterprises will squeeze more out of the H100s they already own.
- **Efficiency becomes the competitive edge.** Quantisation, batching, routing to a small specialised model instead of a frontier model for the repeated gate — these were nice-to-have six months ago. Now they are the difference between a service that has margin and one that does not.
- **"Local" gets more attractive.** A decent GPU in a desktop is now a serious answer for work that does not need to leave the house. That is partly about privacy and partly about not caring what the rental index did this week.
- **Data centres become political.** Electricity bills and water in rural communities are how a pricing story turns into an election issue. Watch the tariffs.

## Where I think this goes

I would not predict the crash cleanly. I would predict a split.

The older generation will keep getting cheaper relative to the frontier. An H100 is not going to become rare; it is going to become the second-tier capacity, and the B-series and whatever follows will carry the premium. The binding constraint for the next two years is memory capacity and power, not the number of dies Nvidia can make. Watch DRAM contract prices before you watch the GPU rental index — the memory quote moved first.

Then comes the correction, whenever the new fabs come online and whoever blinks first. TrendForce's 2027–28 timeline is as good a guess as any. When supply normalises, the price fall will not undo the damage already done: the phone someone overpaid for, the studio that could not buy a card, the household with a higher bill. Those are the real costs of a shortage, and they outlast it.

The price of a GPU is not really the story. It is the thermometer. The fever is that we have moved from a decade of "compute is cheap, spend it" to a few years of "compute is scarce, allocate it". Every technology choice made now — a model size, a hardware refresh, a data centre site — is a bet about how long that lasts.

I would keep the bets small and the options open.
