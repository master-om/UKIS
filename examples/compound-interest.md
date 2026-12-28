# Example explanation: Compound interest

This worked example shows how UKIS applies its framework to a beginner question in finance with the **give examples** and **step by step** modes. It is a teaching example, not individualized financial advice.

## Level 1: The big picture

**What is compound interest?** It is interest calculated on both the original amount of money and the interest that has already been added to it. In plain language: your interest starts earning interest of its own.

**Why should you understand it?** The same mechanism works for you when you save or invest, and against you when you borrow. It explains why starting early matters, why debt can snowball, and why comparing loans by monthly payment alone can mislead.

**What problem does it answer?** Given an amount today, a rate, and time, how much will it become if returns are reinvested rather than spent or withdrawn?

**Where does it fit?** It is the core of the time value of money. It connects to inflation, discounting, bond pricing, loan amortization, and investment returns.

**Simple example.** Put $1,000 in an account paying 5% once a year and leave the interest in the account:

- End of year 1: $1,000.00 + 5% of $1,000.00 = $1,050.00.
- End of year 2: $1,050.00 + 5% of $1,050.00 = $1,102.50.

The second year's interest is $52.50, not $50.00, because the first year's $50.00 is now earning interest too. That extra $2.50 is the first sign of compounding.

## Level 2: Fundamentals and terminology

- **Principal (P):** the starting amount, before any interest.
- **Interest rate (r):** the rate charged or earned per period, usually quoted per year. In formulas, use a decimal: 6% = 0.06.
- **Compounding period:** how often interest is added. Common choices are yearly, monthly, daily, or continuously.
- **Time (t):** the number of years the money stays invested or borrowed.
- **Compounding frequency (n):** the number of compounding periods per year: 1 for yearly, 12 for monthly, 365 for daily.
- **Simple interest:** interest paid only on the principal. It grows linearly: $10,000 at 6% for 3 years earns $10,000 x 0.06 x 3 = $1,800.
- **Compound interest:** interest paid on principal plus previously accumulated interest. For the same case, the total interest is $1,966.81.
- **Nominal versus effective annual rate:** the nominal rate is the quoted annual rate before compounding within the year. The effective annual rate (EAR) is the actual annual growth after that compounding. They are not the same when compounding is more frequent than yearly.

### The formula

For discrete compounding:

```text
A = P x (1 + r / n)^(n x t)
```

where:

- `A` = final amount (principal plus interest)
- `P` = principal
- `r` = nominal annual interest rate as a decimal
- `n` = compounding periods per year
- `t` = time in years

The assumptions matter: the rate stays constant, all interest is reinvested at the same rate, there are no fees, taxes, deposits, or withdrawals, and the money stays invested for the full period. Real accounts often break one or more of these assumptions.

## Level 3: How the mechanism works, step by step

**Worked example.** You deposit $10,000 at a nominal annual rate of 6%, compounded monthly, for 3 years.

1. **List the inputs:** P = $10,000; r = 0.06; n = 12; t = 3.
2. **Find the periodic rate:** r / n = 0.06 / 12 = 0.005, or 0.5% per month.
3. **Find the total number of periods:** n x t = 12 x 3 = 36 months.
4. **Apply the formula:** A = 10,000 x (1.005)^36.
5. **Evaluate the growth factor:** (1.005)^36 ≈ 1.1966805. Each dollar grows by about 19.66805% over the three years.
6. **Multiply by the principal:** A = 10,000 x 1.1966805 = $11,966.805..., which rounds to **$11,966.81**.
7. **Split the result:** interest earned = $11,966.81 - $10,000 = **$1,966.81**.
8. **Compare with simple interest:** simple interest is $10,000 x 0.06 x 3 = **$1,800.00**. Compounding adds **$166.81** more.

**Why does it accelerate?** Each month's interest is calculated on a slightly larger balance than the month before. The monthly interest amounts are tiny at first and grow over time. Over many periods this produces exponential growth, while simple interest produces a straight line.

### Comparing compounding frequencies

Using the same $10,000, 6% nominal rate, and 3 years:

| Compounding | Formula | Final amount | Interest |
| --- | --- | --- | --- |
| Simple interest | 10,000 x (1 + 0.06 x 3) | $11,800.00 | $1,800.00 |
| Yearly | 10,000 x (1.06)^3 | $11,910.16 | $1,910.16 |
| Monthly | 10,000 x (1 + 0.06/12)^(12 x 3) | $11,966.81 | $1,966.81 |

Monthly compounding adds **$56.65** compared with yearly compounding in this example. More frequent compounding helps the saver or hurts the borrower, but the rate and time usually matter much more than small changes in frequency.

### Variations worth knowing

- **Different rates:** at 5% compounded yearly, $1,000 grows to $1,000 x (1.05)^10 = $1,628.89 after 10 years.
- **The Rule of 72:** a rough mental shortcut says money doubles in about 72 / annual rate years. At 6%, 72 / 6 = 12 years. The exact calculation is ln(2) / ln(1.06) ≈ 11.9 years. It is an approximation, best for modest rates, not a law.
- **Continuous compounding:** as compounding becomes infinitely frequent, A = P x e^(r x t), where e ≈ 2.71828. At 6% for 3 years, $10,000 becomes about $11,972.17, only slightly above monthly compounding.
- **Debt works the same way:** credit-card balances, loans, and unpaid interest can compound against the borrower. Minimum payments can stretch repayment for years because interest is added faster than the principal falls.
- **Real returns:** inflation reduces purchasing power. If an account earns 6% while inflation is 4%, the real return is roughly 2%, not 6%. Fees and taxes reduce it further.

## Level 4: Advanced understanding

- **Nominal versus effective rate:** the effective annual rate for 6% compounded monthly is (1 + 0.06/12)^12 - 1 ≈ 0.061678, or **6.1678%**. Always compare loans or savings using the same rate definition; APR and APY are not interchangeable in every context, and lender-specific rules affect what is included.
- **Equation of value:** future value and present value are two directions of the same relationship: PV = A / (1 + r/n)^(n x t). Discounting reverses compounding.
- **Variable returns:** market returns are not a constant rate. The arithmetic average return overstates the growth of a volatile series; the geometric mean or money-weighted return is more appropriate. Sequence of returns matters when money is added or withdrawn.
- **Edge cases:** negative rates reduce the balance; fees can make the effective rate lower than the advertised rate; taxes may be due on interest as it accrues; inflation can make a positive nominal return negative in real terms; an emergency withdrawal can interrupt compounding.
- **Unresolved or situational questions:** the best account, loan, or investment depends on risk tolerance, time horizon, liquidity needs, taxes, and jurisdiction.

## Level 5: Practical applications

1. **Compare offers on the same basis.** Convert quoted rates to the same compounding convention and include fees. A 6.00% rate compounded monthly is not identical to 6.00% compounded yearly.
2. **Use a calculator or spreadsheet.** In a spreadsheet, `=FV(rate_per_period, number_of_periods, 0, -principal)` handles the arithmetic; make sure the rate and period count match.
3. **Check the assumptions.** Is the rate fixed or variable? Is interest reinvested? Are there monthly contributions or withdrawals? What fees apply?
4. **Start early when saving.** Time in the market gives compounding more periods to work, but higher returns usually come with higher risk and uncertainty.
5. **Attack high-interest debt first.** Because compounding works against borrowers, paying down a high-rate balance faster can save more than earning a lower rate elsewhere, after accounting for taxes and risk.

**Common beginner mistakes:**

- Using the annual rate as the monthly rate, or using 3 years with 12 compounding periods without multiplying 12 x 3.
- Comparing a 6% monthly-compounded rate directly with a 6% yearly-compounded rate as if they were identical.
- Forgetting fees, taxes, or inflation.
- Assuming a past or advertised return is guaranteed in the future.
- Thinking compounding is always good: for borrowers it is a cost, not a benefit.

## Level 6: Critical thinking

- **Misconception: "Compound interest guarantees growth."** It guarantees the arithmetic only if the rate stays positive and the assumptions hold. Investments can lose value, and fees or inflation can erase nominal gains.
- **Misconception: "A lower monthly payment means a cheaper loan."** A longer term can mean a lower payment but more total interest. Compare total cost, not just cash flow.
- **Misconception: "More frequent compounding makes a huge difference."** It matters, but rate and time usually dominate. The 6.17% effective rate above is only slightly above the 6% nominal rate.
- **Cause and effect:** compounding is a mathematical consequence of reinvesting returns. It does not explain why returns exist; risk, productivity, inflation, and market prices do.
- **Alternative scenario:** with a 2% rate, $10,000 grows to $10,612.08 after 3 years compounded yearly, and the gap versus simple interest is small. Compounding is most dramatic over long periods or with high rates.
- **What experts notice:** the difference between nominal and real returns, the effect of cash flows and volatility, and the asymmetry between guaranteed debt costs and uncertain investment returns.

## Level 7: Consolidation

**Summary.** Compound interest is interest on principal plus previously accumulated interest. With a constant rate and reinvestment, the balance follows A = P x (1 + r/n)^(n x t). The result grows exponentially because each period's interest is earned on a larger base.

**Key takeaways:**

1. Compounding means returns earn returns; the base grows each period.
2. Use the same compounding basis when comparing rates.
3. Time, rate, and contributions matter more than tiny frequency differences.
4. For borrowers the mechanism works in reverse, so high-rate debt can grow quickly.
5. Real outcomes depend on fees, taxes, inflation, risk, and whether the assumptions hold.

**How the concepts connect:** principal and rate define the starting balance and growth per period; frequency and time determine how many times growth is applied; the accumulated balance becomes the next period's base, which creates the exponential curve. Present value simply runs the process backward.

**Glossary:** principal, interest rate, compounding period, compounding frequency, nominal rate, effective annual rate, simple interest, compound interest, future value, present value, real return, Rule of 72.

### Check your understanding

1. Why does $1,000 at 5% grow by more than $50 in year 2?
2. Without calculating, would $10,000 at 6% compounded daily for 3 years be closer to the yearly or the monthly result above? Why?
3. A loan advertises a lower monthly payment over 7 years instead of 5 years. What else must you compare?
4. What happens to the real value of a 3% savings account if inflation is 4%?

**Answers:**

1. Year 2 starts with $1,050, so 5% is calculated on the larger balance: $52.50 instead of $50.00.
2. Closer to the monthly result. Daily compounding adds more frequent growth than monthly, but the extra difference is small because the effective annual rate rises only slightly.
3. Total interest and total repayment, plus fees, early-repayment rules, and whether the rate is fixed or variable.
4. Purchasing power falls by roughly 1% per year before tax, because the 3% nominal return is below 4% inflation.

**Next areas to explore:** present value and discounting, loan amortization schedules, annual percentage rate versus effective annual rate, real versus nominal returns, and the effect of regular contributions.

*The calculations above follow directly from the formulas shown and are rounded at the final step unless stated otherwise.*
