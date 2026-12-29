# PDF copies and frontend export

## PDF copies

Checked with ReportLab 5.2.

**These PDFs are not accessible documents.** Open-source ReportLab writes PDFs with no structure tags, so they do not meet WCAG or PDF/UA ([ReportLab](https://docs.reportlab.com/pdf-accessibility/)). Publish the text as an HTML page for readers and keep the PDF as a reference copy.

A PDF made from extracted text is not a capture of the original page. Keep a WARC or WACZ file when you need evidence. See the `web-archiving` skill.

```python
# pip install reportlab
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

class ArchivePDFGenerator:
    """Write a text reference copy of a record."""

    def __init__(self, output_dir: Path, lang: str = 'en-US'):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.lang = lang
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            'ArchiveTitle', parent=self.styles['Heading1'], fontSize=16, spaceAfter=12
        ))
        self.styles.add(ParagraphStyle(
            'ArchiveMeta', parent=self.styles['Normal'], fontSize=10,
            textColor='#555555', spaceAfter=6
        ))

    def generate(self, record: ArchiveRecord) -> Path:
        # The ID becomes a file name, so refuse one that contains a path.
        if not record.id.replace('-', '').isalnum():
            raise ValueError('Record ID must contain only letters, digits and hyphens')
        output_path = self.output_dir / f"{record.id}.pdf"

        doc = SimpleDocTemplate(
            str(output_path), pagesize=letter, title=record.title,
            author=record.author or 'Unknown',
            subject=f"Archive record {record.id}",
            lang=self.lang, displayDocTitle=True,
        )

        # Paragraph reads its text as markup, so escape all archived text.
        # Without this, one "<" or "&" in an article can stop the build.
        def add(text, style='Normal'):
            story.append(Paragraph(escape(str(text)), self.styles[style]))

        story = []
        add(record.title, 'ArchiveTitle')
        for label, value in [
            ('Author', record.author), ('Date', record.publication_date),
            ('Source', record.publication), ('URL', record.url),
            ('Archive ID', record.id),
        ]:
            add(f"{label}: {value or 'Unknown'}", 'ArchiveMeta')

        if record.summary:
            add('Summary (AI-generated)', 'Heading2')
            add(record.summary)

        add('Full text', 'Heading2')
        for para in record.text.split('\n\n'):
            if para.strip():
                add(para.strip())
                story.append(Spacer(1, 0.1 * inch))

        doc.build(story)
        return output_path
```

The built-in fonts cover Western European text only. Register a TrueType font with `pdfmetrics.registerFont` for other scripts, and open one PDF for each language to check it.

## Export for frontend use

Choose the public fields by name. A full dump can publish copyrighted text or internal notes.

```python
import csv
import json
from dataclasses import asdict
from datetime import date, datetime, timezone
from enum import Enum
from pathlib import Path

PUBLIC_FIELDS = ['id', 'url', 'title', 'author', 'publication_date', 'publication',
                 'content_type', 'summary', 'categories', 'tags', 'era',
                 'entities_mentioned', 'verified']

def to_json(value):
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError(f'Cannot export {type(value).__name__}')

def spreadsheet_cell(value) -> str:
    """Return one CSV cell that a spreadsheet will not run as a formula."""
    if isinstance(value, list):
        value = '; '.join(str(v.value if isinstance(v, Enum) else v) for v in value)
    elif isinstance(value, Enum):
        value = value.value
    text = '' if value is None else str(value)
    return "'" + text if text.startswith(('=', '+', '-', '@', '\t', '\r')) else text

def export_for_frontend(records: list[ArchiveRecord], entities: list[Entity],
                        relationships: list[Relationship], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = [{name: getattr(r, name) for name in PUBLIC_FIELDS} for r in records]

    def write(name, data):
        text = json.dumps(data, indent=2, ensure_ascii=False, default=to_json)
        (output_dir / name).write_text(text, encoding='utf-8')

    write('archive-data.json', {
        'metadata': {
            'total_records': len(rows),
            'last_updated': datetime.now(timezone.utc).isoformat(),
            'schema_version': '2.0',
        },
        'records': rows,
    })
    write('entities.json', [asdict(e) for e in entities])
    write('relationships.json', [asdict(r) for r in relationships])

    with (output_dir / 'archive_records.csv').open('w', newline='', encoding='utf-8') as out:
        writer = csv.DictWriter(out, fieldnames=PUBLIC_FIELDS)
        writer.writeheader()
        writer.writerows({k: spreadsheet_cell(v) for k, v in row.items()} for row in rows)
```

Label AI fields as AI-generated wherever a reader sees them, and show whether a person has verified the record.
