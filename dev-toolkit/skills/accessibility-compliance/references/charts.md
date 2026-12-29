# Accessible charts

- [ ] The title says what the chart shows, and the text gives its main point
- [ ] The data is in a table, visible or one click away
- [ ] Lines and bars are labeled directly, not only in a legend
- [ ] Patterns, shapes, or labels support the color coding
- [ ] Marks have 3:1 contrast with the background and with adjacent marks, or a visible border or label
- [ ] An interactive chart works with a keyboard, and its tooltips open on focus

## Markup

```html
<figure>
  <figcaption>
    <h3>US unemployment rate, 2020-2024</h3>
    <p>The rate was 3.6% in January 2020, jumped to 14.8% in April 2020,
      and stayed between 3.7% and 4.2% during 2024.</p>
  </figcaption>

  <div role="img" aria-label="Line chart of the monthly rate. The data table follows.">
    <!-- Static chart -->
  </div>

  <details>
    <summary>View data table</summary>
    <table>
      <caption>Monthly unemployment rate, seasonally adjusted. Source: BLS, LNS14000000</caption>
      <thead>
        <tr><th scope="col">Month</th><th scope="col">Rate (%)</th></tr>
      </thead>
      <tbody>
        <tr><th scope="row">Jan 2020</th><td>3.6</td></tr>
        <tr><th scope="row">Apr 2020</th><td>14.8</td></tr>
        <!-- One row for each month -->
      </tbody>
    </table>
  </details>
</figure>
```

Use `role="img"` only for a static chart. It hides everything inside it from a screen reader, including the controls of an interactive chart.

## Color palettes

The first two are Paul Tol's [bright and muted schemes](https://sronpersonalpages.nl/~pault/), made for color-blind readers. The other two are from ColorBrewer. Some of these colors are too light for a thin line or for text on white, so check the contrast.

```python
COLOR_PALETTES = {
    'bright': [
        '#4477AA',  # Blue
        '#EE6677',  # Red
        '#228833',  # Green
        '#CCBB44',  # Yellow
        '#66CCEE',  # Cyan
        '#AA3377',  # Purple
        '#BBBBBB',  # Grey
    ],

    'muted': [
        '#332288',  # Indigo
        '#88CCEE',  # Cyan
        '#44AA99',  # Teal
        '#117733',  # Green
        '#999933',  # Olive
        '#DDCC77',  # Sand
        '#CC6677',  # Rose
        '#882255',  # Wine
        '#AA4499',  # Purple
    ],

    # Sequential, single hue (ColorBrewer Blues)
    'sequential_blue': [
        '#f7fbff',
        '#deebf7',
        '#c6dbef',
        '#9ecae1',
        '#6baed6',
        '#4292c6',
        '#2171b5',
        '#084594',
    ],

    # Diverging, for data with a meaningful midpoint (ColorBrewer RdYlBu)
    'diverging': [
        '#d73027',
        '#f46d43',
        '#fdae61',
        '#fee090',
        '#ffffbf',  # Midpoint
        '#e0f3f8',
        '#abd9e9',
        '#74add1',
        '#4575b4',
    ]
}
```

Do not use a red-to-green scale for good and bad values. Red and green are the pair that color-blind readers confuse most.

## Contrast calculator

```python
def contrast_ratio(color1: str, color2: str) -> float:
    """WCAG 2.2 contrast ratio between two hex colors."""
    def luminance(hex_color: str) -> float:
        value = hex_color.lstrip('#')
        channels = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    lighter, darker = sorted((luminance(color1), luminance(color2)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)
```

| Content | AA | AAA |
|---|---|---|
| Text | 4.5:1 | 7:1 |
| Large text (24px, or 18.66px bold) | 3:1 | 4.5:1 |
| Controls and meaningful graphics | 3:1 | none |

Do not round up: 4.49:1 fails.
