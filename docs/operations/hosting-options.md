# Hosting options for a single server (task 6.4)

Status: **a comparison and one recommendation. Nothing has been bought, created or signed up for.**
Researched 2026-12-14 from the providers' own pages, read by a page-fetching helper and then summarised. Every figure below
is the helper's reading of the page named beside it, not something I checked by eye; **look at the live page before you pay**.
Prices are in US dollars as printed; no rupee conversion, tax or card fees are included. Only generic provider pages were
fetched; nothing about this project was sent to any of them.

## What the project needs from one server

- One API process (ADR-019: no extra workers or replicas), the web app, and PostgreSQL 16, as the existing `docker-compose.yml` runs them.
- Uploaded documents are never kept (BYOD), so storage is for the database, images and logs, not files.
- A server in India, because the people it serves are in India. (This is a choice about distance and where data sits. It is not a legal opinion about any data-protection rule.)
- A backup of the database that can be restored, and HTTPS.
- The OCR engine (EasyOCR with PyTorch) is the memory-heavy part. **Its memory use on this stack has not been measured**, so 4 GB is the size to start from and to measure on, not a proven requirement.

## The three options

| | AWS Lightsail, Mumbai | DigitalOcean, Bangalore (BLR1) | Akamai Cloud (Linode), Mumbai |
|---|---|---|---|
| 2 GB plan | $12/mo, 2 vCPU, 60 GB SSD, 3 TB transfer | $12.00/mo, 1 vCPU, 50 GiB SSD, 2,000 GiB transfer | $12.00/mo, 1 CPU, 50 GB, 2 TB transfer |
| 4 GB plan | $24/mo, 2 vCPU, 80 GB SSD, 4 TB transfer | $24.00/mo, 2 vCPU, 80 GiB SSD, 4,000 GiB transfer | $24.00/mo, 2 CPU, 80 GB, 4 TB transfer |
| India region confirmed on the page | **Implied only.** The pricing page mentions Mumbai (halved transfer allowance) but has no region table | **Yes.** Regional page lists "BLR1, Bangalore, India", marked verified 4 Dec 2026, with Droplets, Droplet backups, volumes and managed PostgreSQL ticked | **Yes.** Availability page lists Mumbai and Chennai; but its price table was showing Jakarta, and prices "differ by region for some plans", so the Mumbai price is **not confirmed** |
| Transfer in India | Half the listed allowance (my arithmetic: about 1.5 TB / 2 TB) | As listed | As listed (egress overage $0.005/GB) |
| Backup | Snapshots $0.05/GB-month of snapshot storage used; no daily-schedule detail on the page | 20% of the plan weekly or 30% daily: about $2.40 / $3.60 on the 2 GB, $4.80 / $7.20 on the 4 GB (my arithmetic). Snapshots $0.06/GB-month | $2.50/mo (2 GB), $5.00/mo (4 GB), shown for Jakarta |
| TLS | Not on the page read | Not on the page read | Not on the page read |

**TLS** is the same on all three: the providers' pages say nothing about it, and it does not need to. A reverse proxy on the
server (Caddy or nginx) with a free Let's Encrypt certificate gives HTTPS. It needs a **domain name, which has not been bought**.

### Not compared, and why

- **Vultr**: its pricing and locations pages refused the fetch (403). Nothing about it was read.
- **Oracle Cloud Always Free**: its pages refused the fetch (403). Nothing was read. A free tier is attractive for a student project, but its terms (which regions, whether idle machines are reclaimed, whether the home region can change) need reading by you before relying on it.
- **Azure, Google Cloud and managed-container platforms**: not looked at; they cost more to run for one small server and add moving parts the project does not need.

## Recommendation

**DigitalOcean, Bangalore, the 4 GiB / 2 vCPU Basic Droplet ($24/mo) with daily backups (about $7.20/mo more), about $31 a month before tax, billed in dollars.**

Why this one:
1. It is the only option where the page itself confirmed the India region and that Droplets and backups are offered there, with a date (4 Dec 2026).
2. Backup is a plain percentage, so the monthly cost is known in advance. Lightsail's depends on how much snapshot storage accumulates; Akamai's backup figure was shown for another region.
3. It matches what the project runs today (one Linux machine, Docker, Compose). Nothing here needs a provider-specific service.

Why not the others: Lightsail is close in price and plausible, but Mumbai availability was inferred, not shown. Akamai's Mumbai price and backup price were not confirmed.

What would change this: a free-credit or student offer on any of them (not looked for), a measured memory need above 4 GB, or a requirement to keep data in a particular city.

## What I could not do, and what you decide

- Pick or buy anything. **You choose**; no account has been created.
- Confirm the exact Mumbai and Bangalore prices at the time of purchase, rupee cost with tax, or what a failed payment looks like.
- Measure memory, disk or request speed on any of these machines. Start on the 4 GB plan, measure with the OCR engine running, and resize only if needed.
- Restore a backup. A backup that has never been restored is not yet a backup: do one restore test the day the server is made.

## Sources (read 2026-12-14)

- AWS Lightsail: <https://aws.amazon.com/lightsail/pricing> and <https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.html>
- DigitalOcean: <https://www.digitalocean.com/pricing/droplets> and <https://docs.digitalocean.com/platform/regional-availability/>
- Akamai Cloud: <https://www.akamai.com/cloud/pricing/cpu>, <https://www.akamai.com/cloud/pricing/backups>, <https://www.akamai.com/why-akamai/global-infrastructure/availability>
