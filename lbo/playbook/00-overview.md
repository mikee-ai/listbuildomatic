# OPM List Building — Playbook Overview

Ground-truth reference cached by the orchestrator as Claude system context.

## The arc

| # | Topic | Outcome |
|---|---|---|
| 1 | The simplest scalable lead magnet | Repeatable system that turns blog readers into subscribers using content upgrades plus a 7-day welcome sequence ending in O+B+U (Offer + Bonus + Urgency). |
| 2 | The automated newsletter | Replace broadcasts with sequences. Build an evergreen cycle using snippets (editable windows), flag tags (side sequences), and liquid (dynamic personalization). |
| 3 | Viral list growth | Run a giveaway whose viral coefficient = invite_rate × conversion_rate. >1 ⇒ growth sustains itself. Use SparkLoop. |
| 4 | 10,000 leads a day with Google Ads | GDN 5×3 keyword themes, $1 CPC cap, 3-phase scaling (CPC → CPA → DCO smart-display). $100 safe-start plan. |
| 5 | OPM acquisition | Other People's Money: SparkLoop Creator Network for co-registration; Paved and Jeeng for buying newsletter sponsorships. Self-funded acquisition is profitable immediately. |

## Pre-flight (or nothing works)

**SPF + DKIM + DMARC** must be set on the sending domain. Without them every email defaults to spam, regardless of content quality.

- **SPF** authorizes which servers may send from the domain.
- **DKIM** cryptographically signs each message body.
- **DMARC** verifies the alignment of the two and instructs receivers on what to do when alignment fails (deliver / junk / reject).

## Operating principles

1. **Increase relevance, increase conversion.** Content upgrades work because the offer is literally more of what brought the reader to the page.
2. **Increase earnings before decreasing costs.** Spend 80% of effort raising EPL (upsells, hybrid thank-you, sequence pitches); 20% on lowering CPL.
3. **Cycles, not dead-end funnels.** Funnels abandon subscribers after the launch sequence. Cycles continuously nurture and re-pitch.
4. **Everything points to email.** All channels — ads, SEO, social, OPM — drive to opt-in. The automated newsletter pushes subscribers into funnels later.
5. **Demonstrate domain expertise.** Trust without testimonials is achievable by demonstrating expertise directly via content. Testimonials are third parties doing the same job for you.
6. **Build a world, not just a list.** Subscribers join a universe with consistent voice and recurring characters / themes — not a transactional mailing list.
7. **80% down the page.** Default form placement. Readers who've finished the post are warm; readers at the top haven't earned the right to opt in yet.

## How ListBuildOMatic implements this

The agent system rebuilds Kit-style marketing automation on top of Resend (a transactional email API with no native sequences / tags / snippets / liquid). Sessions 3, 4, 5 are driven by Browser-Use because SparkLoop, Paved, Jeeng, and Google Ads UI flows don't expose APIs for every operation in the playbook. The Google Ads API handles most programmatic work; the UI is used for automation-rule wiring and the DCO smart-display creative wizard.
