# CSS patterns for print-ready documents

## Page setup

```css
@page {
  size: 8.5in 11in;
  margin: 0;
}

@media print {
  body {
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }
}
```

## Page breaks

```css
/* Force page break before element */
.page-break-before {
  page-break-before: always;
  break-before: page;
}

/* Force page break after element */
.page-break-after {
  page-break-after: always;
  break-after: page;
}

/* Prevent page break inside element */
.keep-together {
  page-break-inside: avoid;
  break-inside: avoid;
}
```

## Cover page layout

```css
.cover-page {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 100%;
}

.cover-header {
  /* Top section with logo/org name */
}

.cover-content {
  /* Main title, subtitle, stats */
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.cover-footer {
  /* Date, contact info */
}
```

## Content page layout

```css
.page {
  width: 8.5in;
  height: 11in;
  display: grid;
  grid-template-rows: auto 1fr auto; /* header, body, footer */
  overflow: hidden;
}

.page-header { padding: 0.5in 0.75in 0.1in; }
.page-body   { padding: 0.3in 0.75in; overflow: hidden; }
.page-footer { padding: 0.1in 0.75in 0.3in; }
```

## Typography scale

```css
:root {
  --font-heading: 'Playfair Display', Georgia, serif;
  --font-body: 'Source Sans 3', Arial, sans-serif;

  /* Type scale */
  --text-xs: 0.75rem;    /* 12px - fine print */
  --text-sm: 0.875rem;   /* 14px - captions */
  --text-base: 1rem;     /* 16px - body */
  --text-lg: 1.125rem;   /* 18px - lead text */
  --text-xl: 1.25rem;    /* 20px - subheadings */
  --text-2xl: 1.5rem;    /* 24px - section heads */
  --text-3xl: 2rem;      /* 32px - page titles */
  --text-4xl: 2.5rem;    /* 40px - cover title */
  --text-5xl: 3rem;      /* 48px - hero title */
}
```

## Color variables

```css
:root {
  --color-primary: #CA3553;
  --color-secondary: #000000;
  --color-background: #FFFFFF;
  --color-text: #2d2a28;
  --color-muted: #666666;
  --color-border: #e5e5e5;
}
```

## Budget tables

```css
.budget-table {
  width: 100%;
  border-collapse: collapse;
}

.budget-table th {
  background: var(--color-primary);
  color: white;
  padding: 0.5rem 0.75rem;
  text-align: left;
  font-weight: 600;
}

.budget-table td {
  padding: 0.5rem 0.75rem;
  border-bottom: 1px solid var(--color-border);
}

.budget-table .total-row {
  background: var(--color-primary);
  color: white;
  font-weight: 700;
}

.budget-table .amount {
  text-align: right;
  font-variant-numeric: tabular-nums;
}
```

## Stat blocks

```css
.stats-row {
  display: flex;
  justify-content: space-around;
  gap: 1rem;
}

.stat-block {
  text-align: center;
}

.stat-number {
  font-size: var(--text-4xl);
  font-weight: 700;
  color: var(--color-primary);
  line-height: 1;
}

.stat-label {
  font-size: var(--text-sm);
  color: var(--color-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
```

## Pull quotes

```css
.pull-quote {
  border-left: 4px solid var(--color-primary);
  padding-left: 1.5rem;
  margin: 1.5rem 0;
  font-size: var(--text-lg);
  font-style: italic;
  color: var(--color-text);
}

.pull-quote cite {
  display: block;
  margin-top: 0.5rem;
  font-size: var(--text-sm);
  font-style: normal;
  color: var(--color-muted);
}
```

## Two-column layout

```css
.two-column {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
}

.sidebar-layout {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 1.5rem;
}
```

## Chromium PDF generation

```bash
google-chrome --headless --no-pdf-header-footer \
  --print-to-pdf=output.pdf "file://$PWD/document.html"
```

A snap-packaged Chromium can read and write only inside its own directories.
For that build, stage the files there:

```bash
WORK_DIR="$(mktemp -d "$HOME/snap/chromium/common/pdf-work.XXXXXX")"
cp document.html "$WORK_DIR/"
chromium --headless --no-pdf-header-footer \
  --print-to-pdf="$WORK_DIR/output.pdf" "file://$WORK_DIR/document.html"
cp "$WORK_DIR/output.pdf" ./ && rm -r "$WORK_DIR"
```
