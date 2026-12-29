# Rendering in a notebook

Jupyter already runs an event loop, so Playwright's sync API fails there. Use this version, with the helpers from the skill's extraction cascade, and `await` it in a cell.

```python
from playwright.async_api import async_playwright


async def render(url: str) -> ScrapingResult | None:
    try:
        url = validate_public_url(url)
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page(user_agent=HEADERS['User-Agent'])

            async def allow_public_route(route):
                try:
                    validate_public_url(route.request.url)
                except (OSError, ValueError):
                    await route.abort('blockedbyclient')
                    return
                await route.continue_()

            await page.route('**/*', allow_public_route)
            response = await page.goto(url, wait_until='domcontentloaded')
            if response and response.status in STOP_STATUS_CODES:
                raise AccessDeniedError(f'HTTP {response.status}')
            validate_public_url(page.url)
            await page.wait_for_function(
                'min => document.body.innerText.length >= min', arg=MIN_TEXT, timeout=15_000)
            content = await page.evaluate(
                "() => (document.querySelector('article, main') ?? document.body).innerText")
            return ScrapingResult(content, await page.title(), 'playwright')
    except AccessDeniedError:
        raise
    except Exception:
        log.warning('Playwright failed for %s', url, exc_info=True)
    return None

# result = await render('https://example.com')
```
