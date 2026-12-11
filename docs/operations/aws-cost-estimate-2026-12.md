# AWS hosting cost estimate for the pilot, December 2026

**Status, 2026-12-11:** estimate for budgeting, not a quote. Prices were taken from third-party
price trackers on this date (sources at the end), not from the AWS Pricing Calculator. Check them
there before committing money.

**Result: budget ₹17,000 a month, ₹2,04,000 a year,** for one production environment in AWS Mumbai
(ap-south-1), including 18% GST and a 10% margin for price and exchange-rate changes.

## What is priced

One production deployment that keeps the existing design: the API runs as a single process
(ADR-019) behind Caddy on one server (ADR-035). One change from ADR-035 is assumed: the database
moves to **Amazon RDS for PostgreSQL**, which gives automated backups and point-in-time restore off
the server. That settles ADR-035's open point that backups on the same server do not survive losing
it. Adopting this needs its own ADR.

| Item | Size | Rate (USD) | USD a month |
|---|---|---|---|
| App server, EC2 m6i.large | 2 vCPU, 8 GiB, not burstable; OCR models need the memory | $0.1010 an hour × 730 h | 73.73 |
| Server disk, EBS gp3 | 40 GB (images about 3 GB, logs, headroom) | about $0.096 per GB-month | 3.84 |
| Server disk snapshots | about 20 GB, 7 days kept | about $0.05 per GB-month (assumed) | 1.00 |
| Database, RDS PostgreSQL db.t4g.small, single zone | 2 vCPU, 2 GiB; holds extracted facts only, never documents | $0.042 an hour × 730 h | 30.66 |
| Database storage | 20 GB; automated backups up to this size are free | about $0.131 per GB-month (assumed) | 2.62 |
| Public IPv4 address | 1 | $0.005 an hour × 730 h | 3.65 |
| DNS, Route 53 hosted zone | 1 | $0.50 a month | 0.50 |
| Logs and alarms, CloudWatch | small volume | allowance | 5.00 |
| Off-site encrypted backup copies, S3 | a few GB | allowance | 1.00 |
| Staging server, EC2 t3.large, run only when testing | about 100 hours a month | $0.0896 an hour | 8.96 |
| Data transfer out | under 100 GB a month, within the free allowance | — | 0.00 |
| **AWS total** | | | **130.96** |

## In rupees

| Line | ₹ a month |
|---|---|
| AWS total at ₹93 per US dollar | 12,179 |
| GST at 18% (AWS India bills GST to Indian customers) | 2,192 |
| Groq language-model API (pilot volume is small; allowance) | 1,000 |
| Domain, `.in` renewal at about ₹899 a year | 75 |
| Subtotal | 15,446 |
| Margin, 10% | 1,545 |
| **Budget** | **about 17,000** |

## What would change the number

- **Cheaper:** a one-year Compute Savings Plan or Reserved Instance lowers the EC2 and RDS lines.
  Not assumed here, because the pilot may stop at a gate.
- **More expensive:** Multi-AZ RDS (roughly doubles the database line), a bigger server if OCR is
  slow under load, or a managed load balancer (not needed for one server).
- The Groq price for `openai/gpt-oss-120b` differs between sources ($0.15–0.33 per million input
  tokens, $0.60–0.75 per million output tokens). At pilot volume either is under ₹1,000 a month.

## Sources (opened 2026-12-11)

- EC2 m6i.large and t3.large, ap-south-1: [DoiT m6i.large](https://www.doit.com/compute/spot/ap-south-1/m6i.large),
  [DoiT t3.large](https://www.doit.com/compute/spot/ap-south-1/t3.large)
- RDS db.t4g.small, Mumbai: [Sparecores](https://sparecores.com/database/aws/db.t4g.small),
  [Bytebase](https://www.bytebase.com/dbcost/rds/instance/db.t4g.small/)
- EBS gp3, India: [Cloudfy Systems, AWS pricing India 2026](https://cloudfysystems.com/blog/aws-cloud-pricing-india-2026)
- GST on AWS in India: [AWS tax help, India](https://aws.amazon.com/tax-help/india)
- Groq pricing: [groq.com/pricing](https://groq.com/pricing),
  [PricingSaaS report](https://pricingsaas.com/news/article/groq-raised-gpt-oss-120b-and-20b-token-prices)
- `.in` domain: [BigRock](https://www.bigrock.in/dotin-domains)
- Exchange rate, early December 2026 (about ₹92.5–93): [Pound Sterling Live](https://www.poundsterlinglive.com/data/currencies/usd-pairs/USDINR-exchange-rate/history/2026)
