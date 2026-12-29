---
name: newsletter-publishing
description: "Plan, build, and send an email newsletter: strategy, HTML template, list hygiene, Gmail/Yahoo/Outlook sender rules, consent law, platform choice, and metrics. Use when starting, moving, or fixing a newsletter."
---

# Newsletter publishing

Practical workflows for building and managing email newsletters for journalism and academia.

## When to activate

- Creating a new newsletter from scratch
- Designing email templates for journalism content
- Building and segmenting subscriber lists
- Analyzing newsletter performance metrics
- Planning editorial calendars for newsletters
- Migrating between newsletter platforms
- Improving deliverability and open rates

## Newsletter architecture

### Content strategy framework

```markdown
## Newsletter strategy document

### Core identity
- **Name**:
- **Tagline** (one line):
- **What readers get**: [specific value proposition]
- **Frequency**: [ ] Daily [ ] Weekly [ ] Bi-weekly [ ] Monthly

### Target audience
- Primary reader:
- What they care about:
- Why they'll subscribe:
- What they'll do with this info:

### Content pillars
1. [Core topic 1] - [how often]
2. [Core topic 2] - [how often]
3. [Recurring feature] - [how often]

### Voice and tone
- Formal ↔ Conversational: [1-5]
- Serious ↔ Light: [1-5]
- Reported ↔ Personal: [1-5]

### Success metrics (first 6 months)
- Subscriber goal:
- Target open rate:
- Target click rate:
```

### Issue structure template

```markdown
## [Newsletter Name] - Issue #[XX]
**Date**: [Date]
**Subject line**: [Subject]
**Preview text**: [First 50-90 characters readers see]

---

### Opening hook
[2-3 sentences that make readers want to keep reading]

### Main story
[Your primary content - 300-600 words for most newsletters]

### Secondary items (if applicable)
- **Quick hit 1**: [Brief item with link]
- **Quick hit 2**: [Brief item with link]

### Recurring section
[Weekly column, data point, recommendation, etc.]

### Sign-off
[Personal note, call to action, or preview of next issue]

---

**Unsubscribe** | **Preferences** | **Forward to a friend**
```

## Technical implementation

### HTML email template (responsive)

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{newsletter_name}}</title>
  <style>
    /* Reset styles for email clients */
    body { margin: 0; padding: 0; width: 100%; }
    table { border-collapse: collapse; }
    img { border: 0; display: block; }

    /* Responsive container */
    .container {
      max-width: 600px;
      margin: 0 auto;
      font-family: Georgia, serif;
      font-size: 18px;
      line-height: 1.6;
      color: #333;
    }

    /* Dark mode support */
    @media (prefers-color-scheme: dark) {
      .container { background-color: #1a1a1a; color: #e0e0e0; }
      a { color: #6db3f2; }
    }

    /* Mobile styles */
    @media only screen and (max-width: 480px) {
      .container { padding: 15px !important; }
      h1 { font-size: 24px !important; }
    }
  </style>
</head>
<body>
  <table role="presentation" width="100%">
    <tr>
      <td align="center" style="padding: 20px;">
        <div class="container">
          <!-- Header -->
          <table width="100%">
            <tr>
              <td style="padding-bottom: 20px; border-bottom: 2px solid #333;">
                <h1 style="margin: 0;">{{newsletter_name}}</h1>
                <p style="margin: 5px 0 0; color: #666;">{{issue_date}}</p>
              </td>
            </tr>
          </table>

          <!-- Content -->
          <table width="100%">
            <tr>
              <td style="padding: 30px 0;">
                {{content}}
              </td>
            </tr>
          </table>

          <!-- Footer -->
          <table width="100%">
            <tr>
              <td style="padding-top: 20px; border-top: 1px solid #ddd; font-size: 14px; color: #666;">
                <p>You're receiving this because you subscribed to {{newsletter_name}}.</p>
                <p>
                  <a href="{{unsubscribe_url}}">Unsubscribe</a> |
                  <a href="{{preferences_url}}">Update preferences</a>
                </p>
              </td>
            </tr>
          </table>
        </div>
      </td>
    </tr>
  </table>
</body>
</html>
```

## Subscriber management

Use a sending platform. Do not write your own subscriber system: consent records, unsubscribe requests, bounces, and complaints carry legal duties.

If you must connect your own signup form or database:

- Keep a new address as **pending** until the person confirms by email. Store the time, source page, and wording that they agreed to.
- Never make an unsubscribed or complained address active again from an import. Keep a suppression list and check every import against it.
- Use a random token in unsubscribe links. A hash of the email address is not secret, so anyone who knows the address could unsubscribe that person.

### List hygiene

| Signal | Action |
|--------|--------|
| Hard bounce | Remove at once |
| Spam complaint | Suppress at once and never mail again |
| No click, reply, or site visit in 6 months | Send one or two messages that ask if they want to stay |
| No answer to those messages | Remove |

Send re-engagement messages in small batches and watch the complaint rate. People who forgot that they subscribed are more likely to report spam.

Do not remove a reader because of opens alone. See "Metrics" for the reason.

### Segments

- **By interest:** topics chosen at signup, links clicked, survey answers
- **By source:** website form, referral, social media, event, registration wall
- **By activity:** clicked or replied in the last 90 days, 180 days, or not at all

## Subject line optimization

### High-performing patterns

```markdown
## Subject line formulas that work

### For news/journalism
- **Breaking format**: "Breaking: [Concise news]"
- **Numbers**: "[X] things we learned about [topic]"
- **Question**: "Why did [entity] do [thing]?"
- **Direct**: "[Topic]: What you need to know"

### For analysis/opinion
- **Take**: "The real story behind [event]"
- **Contrarian**: "Why everyone is wrong about [topic]"
- **Insider**: "What [industry] insiders know about [topic]"

### What to avoid
- ALL CAPS
- Excessive punctuation!!!
- Clickbait that doesn't deliver
- Spam trigger words (FREE, URGENT, ACT NOW)
- Misleading preview text
```

### Subject line tests

Split a random sample in half, send both versions at the same time, and send the better one to the rest. Decide on clicks, not opens. With a small list, one test proves little: a few hundred people in each half can produce a 5-point difference by chance. Repeat the same idea across several issues before you trust it.

## Deliverability best practices

### Email authentication setup

Copy the exact SPF and DKIM values from your sending platform. A domain can have only one SPF record.

```text
SPF    example.com           TXT  v=spf1 include:<your platform's domain> ~all
DKIM   <selector>._domainkey TXT  <public key from your platform>
DMARC  _dmarc.example.com    TXT  v=DMARC1; p=none; rua=mailto:dmarc-reports@example.com
```

Before the first send:

- [ ] SPF, DKIM, and DMARC pass on a test message (view the original message headers)
- [ ] Volume grows over days or weeks on a new domain
- [ ] Hard bounces are off the list
- [ ] The unsubscribe link and header both work
- [ ] A physical postal address is in the footer (CAN-SPAM)
- [ ] The test lands in the inbox at Gmail, Yahoo, and Outlook

### Gmail, Yahoo, and Outlook sender rules

Checked December 29, 2026. Meet the strictest rule in each row and you meet all three.

| | Gmail | Yahoo | Outlook.com |
|---|---|---|---|
| Who | About 5,000 or more messages in 24 hours to personal Gmail accounts, counted across all subdomains. The status is permanent | "Bulk senders," no published number | More than 5,000 a day |
| SPF and DKIM | Both | Both | Both must pass |
| DMARC | At least `p=none`, aligned with SPF or DKIM | At least `p=none`, aligned | At least `p=none`, aligned |
| One-click unsubscribe | Required for marketing mail, honored within 2 days | Required (mailto also accepted), honored within 2 days | Working unsubscribe link recommended |
| Spam complaints | Below 0.1%; never 0.3% | Below 0.3% | No published number |
| Result of failure | Temporary and permanent rejections since November 2025, or the spam folder | Rejection or spam folder | `550 5.7.515` rejection or junk folder |

Also necessary for Gmail: a DKIM key of at least 1024 bits (use 2048), valid forward and reverse DNS for the sending IP, and TLS.

One-click unsubscribe (RFC 8058) needs two headers, `List-Unsubscribe` with an HTTPS address and `List-Unsubscribe-Post: List-Unsubscribe=One-Click`. The address must work without a login. Put a visible link in the body too.

A sending platform sets most of this after you verify your domain. You still own two things: the DMARC record, and a list that people asked to join. Check [Google Postmaster Tools](https://postmaster.google.com) for your real complaint rate.

The DMARC standard is now [RFC 9989](https://www.rfc-editor.org/info/rfc9989) (May 2026). Start with `p=none`, read the reports until all your real senders pass, then move to `quarantine` or `reject`.

Sources: [Google guidelines](https://support.google.com/mail/answer/81126) and [FAQ](https://support.google.com/mail/answer/14229414), [Yahoo best practices](https://senders.yahooinc.com/best-practices/), [Microsoft announcement](https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730).

### Spam score checklist

```markdown
## Before you send

### Content checks
- [ ] No spam trigger words
- [ ] Text-to-image ratio good (mostly text)
- [ ] All links are to reputable domains
- [ ] No URL shorteners (use full links)
- [ ] Plain text version included

### Technical checks
- [ ] From address matches sending domain
- [ ] Reply-to address is monitored
- [ ] Preheader text is set
- [ ] Images have alt text
- [ ] Links are not broken
```

## Metrics

| Metric | Use it for | Caution |
|--------|-----------|---------|
| Click rate (clicks / delivered) | Which stories readers want | Security scanners add false clicks. Filter clicks that arrive within seconds of delivery |
| Replies, forwards, and site visits | Loyalty | |
| Unsubscribes and complaints per issue | Content or frequency problems | Look at the trend, not one issue |
| Net list growth | Reach | Count confirmed subscribers only |
| Open rate | A rough trend within your own list | Apple Mail Privacy Protection loads images whether or not the person reads. Do not use opens to compare lists or remove readers |

For scale, [Omeda's report on media newsletters](https://www.omeda.com/blog/newsletter-benchmarks-media/) for the first half of 2026 gives medians of 31.6% opens, 1.16% clicks, and 0.09% unsubscribes. A small list of people who know you will usually do better. Compare each issue with your own last 10 issues first.

## Platform comparison

Prices checked December 29, 2026. Confirm them before you choose.

| Platform | Best for | Cost | Notes |
|----------|----------|------|-------|
| [Substack](https://substack.com/going-paid) | Writer-first, paid subscriptions | Free; keeps 10% of paid subscriptions, plus card fees | Built-in payments and network |
| [Buttondown](https://buttondown.com/pricing) | Small lists, developers | Free to 100 subscribers | Markdown, API |
| [Ghost(Pro)](https://ghost.org/pricing/) | Publications with memberships | From $18 a month billed yearly; rises with members; 0% cut | Full website; open source, so you can host it yourself |
| [beehiiv](https://www.beehiiv.com/pricing) | Growth | Free to 2,500 subscribers; 0% cut | Referral and ad tools |
| [Kit](https://kit.com/pricing) (was ConvertKit) | Creators, automation | Free to 10,000 subscribers with limits | |
| [Mailchimp](https://mailchimp.com/pricing/) | Small organizations | Free to 250 contacts and 500 sends a month | |

Before you move platforms, export subscribers, consent dates, the suppression list, and paid subscription records. Verify the domain on the new platform and start with your most active readers.

## Legal compliance

### CAN-SPAM requirements (US)

```markdown
- [ ] Accurate "From" name and email
- [ ] Non-deceptive subject line
- [ ] Physical postal address included
- [ ] Working unsubscribe mechanism
- [ ] Unsubscribe honored within 10 business days (Gmail and Yahoo expect 2 days)
- [ ] No purchased lists
```

### GDPR requirements (EU subscribers)

```markdown
- [ ] A legal basis for each address: consent (never a pre-checked box), or the narrow "soft opt-in" for existing customers where national law allows it
- [ ] Clear privacy policy linked
- [ ] Easy unsubscribe process
- [ ] Data export available on request
- [ ] Data deletion on request
- [ ] Record of consent stored
```

## Related skills

- **web-scraping**, Automate content gathering for newsletters
- **data-journalism**, Include data visualizations in emails
- **academic-writing**, Write clear, structured content
- **newsroom-style**, AP Style enforcement on newsletter copy
- **fact-check-workflow**, Verify claims before they hit subscribers' inboxes
- **ai-writing-detox**, Strip AI patterns from drafts
