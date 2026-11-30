# Title
I Simulated 10,000 Americans Investing $100 a Month

# Description
Same $100 a month, same 40 years, same $48,000 in. Some retired with $97K, others with $719K. I simulated 10,000 lives on 152 years of real US stock market data to find out what decides which one you get.

0:00 Same money, different lives
0:11 The deal
0:32 152 years of real market data
0:55 How 10,000 lives were built
1:18 40 years, 10,000 people
1:35 Where they landed
2:00 Luckiest vs. unluckiest
2:19 Reality check: every real 40-year stretch
2:55 The panic rule
3:19 What panicking cost
3:49 Starting 10 years late
4:21 What actually decided who got rich

METHOD
- Data: Robert Shiller's monthly US stock market dataset (S&P Composite and predecessor indexes), January 1871 to June 2023: prices, dividends and CPI. Tidied CSV: github.com/datasets/s-and-p-500
- Total returns (dividends reinvested), adjusted for inflation. All amounts are in today's dollars. No fees, no taxes.
- 10,000 lives: each 40-year path is built from randomly drawn real 3-year stretches of history (block bootstrap). Seed 20261130.
- Reality check: all 1,350 real, unshuffled 40-year windows in the data.
- Panic rule: sell everything to cash after a 30% drop from the portfolio's peak, keep saving into cash (cash assumed to keep pace with inflation), buy back once the market is back to its pre-sale high.

KEY NUMBERS
Median at 65: $260K. 10th percentile: $97K. 90th percentile: $719K. 1.2% ended below $48K.
Real windows: median $220K, worst $78K (start Jan 1881), best $511K (start Aug 1919), none below $48K.
Panic rule: 91% hit a 30% drop at least once; their median fell from $244K to $139K (-43%).
Start at 35: $100/mo -> $123K. $200/mo -> $245K.

This is a simulation for education, not financial advice. Past returns don't guarantee future ones.

# Tags (disambiguation only)
investing 100 a month, s&p 500 simulation, dollar cost averaging, compound interest, monte carlo simulation, retirement savings, stock market history, robert shiller data
