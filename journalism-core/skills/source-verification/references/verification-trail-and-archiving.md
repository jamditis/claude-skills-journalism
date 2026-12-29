## Building a verification trail

### Documentation template

```markdown
## Verification record

**Claim being verified:**
[State the specific claim]

**Source of claim:**
- Name/account:
- Platform:
- Date first seen:
- URL (archived):

**Verification steps taken:**

### Step 1: [Description]
- Action taken:
- Tool/method used:
- Result:
- Screenshot/evidence saved: [filename]

### Step 2: [Description]
- Action taken:
- Tool/method used:
- Result:
- Screenshot/evidence saved: [filename]

[Continue for each step]

**Corroborating sources:**
1. [Source 1] - [What it confirms]
2. [Source 2] - [What it confirms]
3. [Source 3] - [What it confirms]

**Contradicting information:**
1. [Source] - [What it contradicts]

**Confidence assessment:**
- [ ] Verified true
- [ ] Likely true (high confidence)
- [ ] Unverified (insufficient evidence)
- [ ] Likely false (contradicting evidence)
- [ ] Verified false

**Reasoning:**
[Explain your conclusion based on evidence]

**Verification completed by:**
**Date:**
```

## Archiving evidence

### Web archiving best practices

Archive every primary-source URL when you decide that it could appear in the story. Pages disappear, change, or move behind a paywall.

1. Save the page at `web.archive.org/save`. For more than a few pages, use the Save Page Now API with a free Internet Archive account; anonymous saves are limited to about 3 a minute and 200 a day.
2. Open the archived copy. Confirm that it shows the text or image you need. A login wall, a consent page, or an error page can also save without a warning.
3. Make a second, independent copy: Perma.cc, your own PDF or WARC file, or both. Many news publishers block the Wayback Machine, so one service is not enough.
4. Record the original URL, the archive URL, the capture time with time zone, and a SHA-256 hash of each file that you keep.

Do not depend on archive.today as the only copy. English Wikipedia deprecated it in February 2026, in part because some snapshots had been altered.

Use the **web-archiving** skill for API calls, batch jobs, and recovery of deleted pages.

### Screenshot documentation

```markdown
## Screenshot best practices

1. **Full page capture**: Use browser extensions for full-page screenshots
2. **Include URL bar**: Shows the source URL
3. **Include timestamp**: System clock visible or add manually
4. **Save metadata**: Note when and how captured
5. **Multiple formats**: Save as PNG (lossless) and PDF
6. **Secure storage**: Hash files and store securely

Recommended tools:
- Hunchly (hunch.ly) - automatic capture and logging
- Screenpresso - full page with annotations
- Browser print-to-PDF - includes URL and date
```
