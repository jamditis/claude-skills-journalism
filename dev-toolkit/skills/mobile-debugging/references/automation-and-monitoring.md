# Automated capture and monitoring

## Playwright

Emulation sets the screen size, touch, and user agent. It does not reproduce a phone's speed, keyboard, or browser bars. Choose the engine that matches the device: `webkit` for an iPhone, `chromium` for a Pixel.

```javascript
import { webkit, devices } from 'playwright';

export async function captureMobileErrors(url, readySelector) {
  const browser = await webkit.launch();
  try {
    const context = await browser.newContext({ ...devices['iPhone 17'] });
    const page = await context.newPage();
    const events = [];

    page.on('console', (msg) => events.push({ type: msg.type(), text: msg.text(), at: msg.location() }));
    page.on('pageerror', (error) => events.push({ type: 'pageerror', text: error.message, stack: error.stack }));
    page.on('requestfailed', (request) => events.push({
      type: 'requestfailed', url: request.url(), text: request.failure()?.errorText
    }));
    page.on('response', (response) => {
      if (response.status() >= 400) events.push({ type: 'http', url: response.url(), text: response.status() });
    });

    try {
      await page.goto(url);
      // Name an element that proves the page is ready, such as 'main'
      if (readySelector) await page.locator(readySelector).first().waitFor();
    } catch (error) {
      events.push({ type: 'load', text: error.message });   // Keep the events so far
    }
    return events;
  } finally {
    await browser.close();
  }
}
```

Attach the listeners before `goto`, or you miss early errors. Do not wait for `networkidle`: a page with analytics or a live feed can never reach it. The `devices` list grows with each release, so check a name before you use it.

## Puppeteer

```javascript
import puppeteer, { KnownDevices } from 'puppeteer';

const browser = await puppeteer.launch();
try {
  const page = await browser.newPage();
  await page.emulate(KnownDevices['iPhone 17']);
  page.on('console', (msg) => console.log(`[${msg.type()}]`, msg.text(), msg.location().url ?? ''));
  page.on('pageerror', (error) => console.error('[page error]', error.message));
  await page.goto('https://example.com', { waitUntil: 'load' });
} finally {
  await browser.close();
}
```

This uses Chrome's engine with an iPhone's screen size. It does not find Safari bugs.

## Real-device clouds

Check the current price and the free allowance on the vendor's page. Do not test a page with private or unpublished data on a shared device.

**BrowserStack**, with Selenium:

```python
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def browserstack_driver():
    options = Options()
    options.set_capability('bstack:options', {
        'deviceName': 'Google Pixel 9',
        'realMobile': 'true',
        'consoleLogs': 'verbose',    # Chrome only
        'networkLogs': 'true',
        'userName': os.environ['BROWSERSTACK_USERNAME'],
        'accessKey': os.environ['BROWSERSTACK_ACCESS_KEY'],
    })
    return webdriver.Remote(
        command_executor='https://hub-cloud.browserstack.com/wd/hub', options=options
    )
```

Call `driver.quit()` in a `finally` block, or the session keeps using your allowance.

**TestMu AI** (LambdaTest until January 2026), with Playwright:

```python
import json
import os
from urllib.parse import quote
from playwright.sync_api import sync_playwright

capabilities = {
    'browserName': 'Chrome',
    'browserVersion': 'latest',
    'LT:Options': {
        'platform': 'Windows 11',
        'user': os.environ['LT_USERNAME'],
        'accessKey': os.environ['LT_ACCESS_KEY'],
        'console': True,
    },
}

with sync_playwright() as p:
    browser = p.chromium.connect(
        'wss://cdp.lambdatest.com/playwright?capabilities=' + quote(json.dumps(capabilities))
    )
    page = browser.new_page()
    page.on('console', lambda msg: print(msg.type, msg.text))
    page.goto('https://example.com')
    browser.close()
```

The endpoint kept its LambdaTest name. This example runs a desktop browser; use the vendor's capability generator for a real phone. The URL holds the access key, so do not log it.

## Error monitoring

**Sentry** (JavaScript SDK 11):

```javascript
import * as Sentry from '@sentry/browser';

Sentry.init({
  dsn: 'YOUR_SENTRY_DSN',
  release: 'site@1.3.0',
  dataCollection: { userInfo: false },
  integrations: [Sentry.browserTracingIntegration(), Sentry.replayIntegration()],
  tracesSampleRate: 0.1,
  replaysSessionSampleRate: 0,
  replaysOnErrorSampleRate: 1.0
});
```

- Since version 11, the SDK collects user identity and request details by default. `dataCollection` replaces `sendDefaultPii`; review each category for your audience.
- Upload source maps in the release build, or stack traces point at minified code.
- Replay masks text and blocks media by default. Keep that setting.

**LogRocket** records sessions, console logs, and network requests:

```javascript
import LogRocket from 'logrocket';

LogRocket.init('your-org/your-app', { dom: { inputSanitizer: true } });
```

A session recording can capture what readers type and read. Get approval, update the privacy notice, ask for consent where the law requires it, and keep recording off for tip forms and account pages.
