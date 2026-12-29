---
name: secure-auth
description: Secure authentication patterns (OWASP, NIST). Use for login, registration, password reset, sessions, JWT, OAuth, MFA, passkeys.
---

# Secure authentication

## Step 0: Check what changed first

The recipes below were verified on 2026-12-29. Security guidance changes faster than this file, so before you apply a recipe, look up the current state of the authentication method you are building (passwords, sessions, JWT, OAuth, MFA, or passkeys):

1. **Standards:** new or replaced NIST, OWASP, IETF, W3C, or CISA documents.
2. **Active exploitation:** recent entries in the CISA Known Exploited Vulnerabilities catalog, and advisories for the libraries in use.
3. **Libraries:** current major versions, deprecations, and changed defaults in the package registry.

Use primary sources and cite them with a date. Scale the check to the change: one targeted lookup is enough for a small fix, and a new design needs all three. Skip it only if you already did it in this session, and say so.

If a current source conflicts with a recipe here, follow the source and tell the user what changed.

---

Authentication patterns for production use. The JavaScript samples target Node 22 or later. They show one concern at a time, so adapt the storage, error handling, and session code to your application.

## Authentication architecture decision

Pick by deployment shape, not by what a tutorial used.

### Sessions

Use sessions when:
- Server-rendered application
- Need immediate logout / revocation
- Single domain
- Simpler to implement correctly

### JWTs (with refresh tokens)

Use JWTs when:
- Multiple services need to verify auth
- Stateless verification preferred (with revocation strategy)
- Mobile app plus API
- Third-party integrations
- High-value APIs benefit from sender-constrained tokens (DPoP per RFC 9449, mTLS per RFC 8705)

### Passkeys-first

Use passkeys (WebAuthn / FIDO2) as the primary factor when:
- The user agent supports WebAuthn (every current Chromium, Firefox, Safari, and major mobile browser does)
- You can run alongside passwords during transition (offer passkey enrollment after first login, keep password as fallback while user installs)
- Phishing resistance is required (government, financial, medical)

Synced passkeys (iCloud Keychain, Google Password Manager, and similar) meet NIST AAL2, not AAL3. SP 800-63B-4 says syncable authenticators SHALL NOT be used at AAL3, which needs a non-exportable key such as a hardware security key or a PIV card.

WebAuthn Level 3 became a W3C Recommendation on 2026-08-25 (https://www.w3.org/TR/webauthn-3/), and CTAP 2.3 has been a FIDO Alliance Proposed Standard since 2026-02-26. See the Passkeys / WebAuthn section below.

**Common mistake:** Using JWTs because a tutorial did, then storing them in localStorage (XSS-vulnerable) and having no revocation strategy. Refresh-token reuse detection and full token validation (issuer, audience, scope, signing-key tenancy) are required, see the Storm-0558 lesson.

## Password storage

The single source of truth for password hashing across this skill. The Session and JWT examples below assume these defaults.

### Default: argon2id

OWASP Password Storage Cheat Sheet (checked 2026-12-29, https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) lists any of 5 equivalent argon2id profiles. Pick whichever fits your server's memory budget; they're calibrated to similar work factors:

- m=47104 KiB (46 MiB), t=1, p=1
- m=19456 KiB (19 MiB), t=2, p=1
- m=12288 KiB (12 MiB), t=3, p=1
- m=9216 KiB (9 MiB), t=4, p=1
- m=7168 KiB (7 MiB), t=5, p=1

```javascript
// Node, argon2 package (current 0.45.3; pre-1.0, pin by minor)
const argon2 = require('argon2');

const hash = await argon2.hash(password, {
  type: argon2.argon2id,
  memoryCost: 19456, // KiB, one of the 5 OWASP-equivalent profiles
  timeCost: 2,
  parallelism: 1
});

// Verify
const valid = await argon2.verify(hash, password);
```

```python
# Python, argon2-cffi
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher(
    memory_cost=19456,  # KiB
    time_cost=2,
    parallelism=1,
)

hashed = ph.hash(password)

try:
    ph.verify(hashed, password)
except VerifyMismatchError:
    # invalid password
    pass
```

RFC 9106 (https://datatracker.ietf.org/doc/rfc9106/) defines a more aggressive "FIRST RECOMMENDED" profile (t=1, p=4, m=2 GiB) intended for server environments with that memory available; OWASP's 5 profiles are the practical floor.

### Alternate: bcrypt

OWASP now limits bcrypt to legacy systems where argon2id and scrypt are not available. Use a cost of 10 or more, as high as your server allows.

bcrypt reads only the first 72 bytes of input. Reject longer passwords. Do not pre-hash with plain SHA-256 or SHA-512: an attacker who has the same fast hash from another breach can test it directly ("password shucking"). If you must accept longer passwords, OWASP recommends `bcrypt(base64(hmac-sha384(password, pepper)))` with the pepper stored outside the database.

```javascript
// Node, bcrypt (current 6.0.0)
const bcrypt = require('bcrypt');

function assertBcryptLength(password) {
  if (Buffer.byteLength(password, 'utf8') > 72) {
    throw new RangeError('Password is longer than bcrypt can read');
  }
  return password;
}

const hashed = await bcrypt.hash(assertBcryptLength(password), 12);
const ok = await bcrypt.compare(assertBcryptLength(password), hashed);
```

### Alternate: scrypt

Acceptable. OWASP minimum is N=2^17, r=8, p=1. Its other listed profiles use less memory and a higher p, for example N=2^16, p=2.

### PBKDF2: only when FIPS-140 required

PBKDF2 is the algorithm to use when FIPS-140 compliance is a hard requirement. Otherwise prefer argon2id. OWASP minimum: 600,000 iterations of PBKDF2-HMAC-SHA256, or 220,000 of PBKDF2-HMAC-SHA512.

### Never

- A password in a command line. Other users can read process arguments, and shells save them in history. Use stdin.
- Plain-text storage. No exceptions, no "just for now," no "we'll fix it before launch."
- Logging the plain-text password in any code path, including error handlers.
- A custom hashing scheme. Roll-your-own is the most common breach precondition.

## Password policy (NIST SP 800-63B-4)

NIST SP 800-63B-4 went FINAL 2025-07-31 (https://csrc.nist.gov/pubs/sp/800/63/b/4/final). The old 800-63B was withdrawn 2025-08-01. The values below come from section 3.1.1.2 and are normative for US federal systems. Treat them as the default elsewhere.

### Length

- Single-factor passwords: **15-character minimum**.
- Multi-factor passwords (one factor among several): 8-character minimum.
- Maximum: at least **64 characters** (verifier MUST allow up to 64; it MAY allow longer).

### Composition

- **No composition rules.** NIST 800-63B-4 section 3.1.1.2: "Verifiers and CSPs SHALL NOT impose other composition rules" (no "must contain uppercase / digit / symbol").
- **Allow Unicode.** Each Unicode code point counts as one character.
- **Allow paste.** Password managers depend on it.

### Rotation

- **No periodic rotation.** Don't force "change every 90 days." Rotate only on evidence of compromise.

### Blocklist (mandatory)

The verifier MUST check candidate passwords against a list of known-compromised values. Use the HaveIBeenPwned k-anonymity API (https://haveibeenpwned.com/API/v3#PwnedPasswords), you submit the first 5 chars of a SHA-1 hash, get back the suffixes that match, never send the password itself.

```javascript
// Check candidate password against HIBP
const crypto = require('crypto');

async function isPwned(password) {
  const sha1 = crypto.createHash('sha1').update(password).digest('hex').toUpperCase();
  const prefix = sha1.slice(0, 5);
  const suffix = sha1.slice(5);

  const res = await fetch(`https://api.pwnedpasswords.com/range/${prefix}`, {
    headers: { 'Add-Padding': 'true' }
  });
  if (!res.ok) {
    // Fail closed on availability blip? Up to your threat model.
    // Default: don't block registration if HIBP is down; log and proceed.
    return false;
  }
  const body = await res.text();
  return body.split('\n').some(line => line.startsWith(suffix));
}
```

### Phishing resistance

NIST 800-63B-4 requires phishing resistance at AAL3, and requires verifiers to offer at least one phishing-resistant option at AAL2. For most consumer applications that option is a passkey. TOTP and SMS are not phishing-resistant.

## Session-based authentication

### Complete Express.js implementation

`connect-redis` is an ES module since version 9 and has no default export, so this sample uses `import`.

```javascript
import express from 'express';
import session from 'express-session';
import { RedisStore } from 'connect-redis';
import { createClient } from 'redis';
import argon2 from 'argon2';

const isProduction = process.env.NODE_ENV === 'production';

const app = express();
// Behind a TLS proxy, set this to the number of proxies you run. Without it,
// secure cookies are not sent and req.ip is the proxy address.
// app.set('trust proxy', 1);
app.use(express.json());

// Redis client for session storage
const redisClient = createClient({ url: process.env.REDIS_URL });
await redisClient.connect();

// Session configuration
app.use(session({
  store: new RedisStore({ client: redisClient }),
  secret: process.env.SESSION_SECRET, // At least 32 random bytes
  name: 'sessionId', // Don't use default 'connect.sid'
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: isProduction, // HTTPS only in prod
    httpOnly: true,  // Not accessible via JavaScript
    sameSite: 'lax', // CSRF protection
    maxAge: 24 * 60 * 60 * 1000 // 24 hours
  }
}));

// Rate limiting for auth endpoints. In-memory and per process: use a shared
// store in production, and add a per-account limit (see api-hardening).
const loginAttempts = new Map();

function checkRateLimit(ip) {
  const attempts = loginAttempts.get(ip) || { count: 0, resetAt: Date.now() + 900000 };

  if (Date.now() > attempts.resetAt) {
    attempts.count = 0;
    attempts.resetAt = Date.now() + 900000; // 15 minute window
  }

  if (attempts.count >= 5) {
    return false;
  }

  attempts.count++;
  loginAttempts.set(ip, attempts);
  return true;
}

// Argon2id parameters, one of the 5 OWASP-equivalent profiles
const ARGON2_OPTS = {
  type: argon2.argon2id,
  memoryCost: 19456, // KiB
  timeCost: 2,
  parallelism: 1
};

// Precompute a real argon2id hash for the user-not-found timing-attack defense.
// Must be a valid hash string at the same parameters used for storage so that
// argon2.verify does the full work, a malformed string would short-circuit at
// parse time and reintroduce the timing channel.
const DUMMY_VERIFY_HASH = await argon2.hash('argon2-timing-defense-init', ARGON2_OPTS);

// Registration
app.post('/auth/register', async (req, res) => {
  const { email, password } = req.body;

  // Validate input
  if (!email || !password) {
    return res.status(400).json({ error: 'Email and password required' });
  }

  // NIST 800-63B-4: 15-char minimum for single-factor passwords
  // (spread counts Unicode code points, as NIST requires; .length does not)
  if ([...password].length < 15) {
    return res.status(400).json({ error: 'Password must be at least 15 characters' });
  }

  // Reject up-front pwned passwords (HIBP k-anonymity)
  if (await isPwned(password)) {
    return res.status(400).json({ error: 'This password has appeared in a known breach. Choose a different one.' });
  }

  // Check if user exists
  const existingUser = await db.query(
    'SELECT id FROM users WHERE email = $1',
    [email.toLowerCase()]
  );

  if (existingUser.rows.length > 0) {
    // This response still reveals that the address is registered. To prevent
    // enumeration, return the same "check your email" reply in both cases and
    // finish registration from a link sent to the address.
    return res.status(400).json({ error: 'Registration failed' });
  }

  // Hash password
  const hashedPassword = await argon2.hash(password, ARGON2_OPTS);

  // Create user
  const result = await db.query(
    'INSERT INTO users (email, password_hash) VALUES ($1, $2) RETURNING id, session_version',
    [email.toLowerCase(), hashedPassword]
  );

  // Create session (new ID, so a planted session cannot carry over)
  req.session.regenerate((err) => {
    if (err) {
      return res.status(500).json({ error: 'Session error' });
    }
    req.session.userId = result.rows[0].id;
    req.session.version = result.rows[0].session_version;
    req.session.createdAt = Date.now();
    res.json({ success: true });
  });
});

// Login
app.post('/auth/login', async (req, res) => {
  const { email, password } = req.body;
  const clientIp = req.ip;

  // Rate limiting
  if (!checkRateLimit(clientIp)) {
    return res.status(429).json({ error: 'Too many attempts. Try again later.' });
  }

  // Validate input
  if (!email || !password) {
    return res.status(400).json({ error: 'Email and password required' });
  }

  // Find user
  const result = await db.query(
    'SELECT id, password_hash, session_version FROM users WHERE email = $1',
    [email.toLowerCase()]
  );

  if (result.rows.length === 0) {
    // Timing attack prevention: full-cost verify against a real precomputed hash.
    // A malformed hash string would make argon2.verify fail at parse time,
    // that's faster than the valid-user path and leaks "user not found" via
    // timing. DUMMY_VERIFY_HASH is computed once at startup so this path
    // does the same work as the real verify.
    await argon2.verify(DUMMY_VERIFY_HASH, password).catch(() => false);
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  const user = result.rows[0];

  // Verify password
  const isValid = await argon2.verify(user.password_hash, password).catch(() => false);

  if (!isValid) {
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  // Regenerate session to prevent fixation.
  // Also regenerate on privilege CHANGE (e.g. role escalation, MFA upgrade), not just login.
  req.session.regenerate((err) => {
    if (err) {
      return res.status(500).json({ error: 'Session error' });
    }

    req.session.userId = user.id;
    req.session.version = user.session_version;
    req.session.createdAt = Date.now();

    // Clear rate limit on successful login
    loginAttempts.delete(clientIp);

    res.json({ success: true });
  });
});

// Logout
app.post('/auth/logout', (req, res) => {
  req.session.destroy((err) => {
    if (err) {
      return res.status(500).json({ error: 'Logout failed' });
    }
    res.clearCookie('sessionId');
    res.json({ success: true });
  });
});

// End every session of one user, for example after a password reset.
// Needs a column:
//   ALTER TABLE users ADD COLUMN session_version INTEGER NOT NULL DEFAULT 1;
// Each login copies the version it read together with the credential. A login
// that is still running during a reset holds the old version and is refused.
async function revokeAllSessions(userId) {
  await db.query(
    'UPDATE users SET session_version = session_version + 1 WHERE id = $1', [userId]);
}

// Auth middleware
async function requireAuth(req, res, next) {
  if (!req.session.userId) {
    return res.status(401).json({ error: 'Authentication required' });
  }

  // Refuse a session from before the last revokeAllSessions call, and any
  // session whose user no longer exists
  const { rows } = await db.query(
    'SELECT session_version FROM users WHERE id = $1', [req.session.userId]);
  if (rows.length === 0 || rows[0].session_version !== req.session.version) {
    return req.session.destroy(() => {
      res.status(401).json({ error: 'Session expired' });
    });
  }

  // Optional: Check session age
  const maxAge = 24 * 60 * 60 * 1000; // 24 hours
  if (Date.now() - req.session.createdAt > maxAge) {
    return req.session.destroy(() => {
      res.status(401).json({ error: 'Session expired' });
    });
  }

  next();
}

// Protected route
app.get('/api/profile', requireAuth, async (req, res) => {
  const user = await db.query(
    'SELECT id, email, created_at FROM users WHERE id = $1',
    [req.session.userId]
  );
  res.json(user.rows[0]);
});
```

## JWT authentication

### Full token validation: the Storm-0558 lesson

Microsoft's Storm-0558 incident (CSRB review, https://www.cisa.gov/resources-tools/resources/CSRB-Review-Summer-2023-MEO-Intrusion) traced to OWA accepting a consumer-key-signed token for enterprise mailboxes, the token-validation library skipped the issuer / audience / scope / signing-key-tenancy checks. Validate every claim every time:

- `iss` (issuer), MUST match your expected issuer string
- `aud` (audience), MUST include your service identifier
- `exp`, `nbf` (expiration / not-before), MUST be enforced; reject expired or future-dated tokens
- `scope`, MUST contain the scope required for the endpoint
- Signing key, MUST belong to the issuer's tenancy, not "any key the JWKS endpoint hands out"

### Complete implementation with refresh tokens

```javascript
const jwt = require('jsonwebtoken');
const crypto = require('crypto');
const cookieParser = require('cookie-parser');

app.use(cookieParser()); // req.cookies is undefined without it

// Token configuration
const ACCESS_TOKEN_SECRET = process.env.ACCESS_TOKEN_SECRET;
const REFRESH_TOKEN_SECRET = process.env.REFRESH_TOKEN_SECRET;
const ACCESS_TOKEN_EXPIRY = '15m';
const REFRESH_TOKEN_EXPIRY = '7d';
const ISSUER = 'https://auth.yourapp.com';
const AUDIENCE = 'https://api.yourapp.com';

// Store refresh tokens (use Redis in production).
// Each entry tracks the family chain so reuse can revoke siblings.
const refreshTokens = new Map();

function generateAccessToken(userId, scopes = []) {
  return jwt.sign(
    { userId, scope: scopes.join(' '), type: 'access' },
    ACCESS_TOKEN_SECRET,
    {
      expiresIn: ACCESS_TOKEN_EXPIRY,
      issuer: ISSUER,
      audience: AUDIENCE
    }
  );
}

function generateRefreshToken(userId, familyId = null) {
  const tokenId = crypto.randomBytes(32).toString('hex');
  const family = familyId || crypto.randomBytes(16).toString('hex');
  const token = jwt.sign(
    { userId, tokenId, familyId: family, type: 'refresh' },
    REFRESH_TOKEN_SECRET,
    {
      expiresIn: REFRESH_TOKEN_EXPIRY,
      issuer: ISSUER,
      audience: AUDIENCE
    }
  );

  refreshTokens.set(tokenId, {
    userId,
    familyId: family,
    createdAt: Date.now(),
    used: false,
    revoked: false
  });

  return { token, familyId: family };
}

// Revoke an entire refresh-token family (used on reuse detection).
function revokeFamily(familyId) {
  for (const [id, entry] of refreshTokens) {
    if (entry.familyId === familyId) {
      entry.revoked = true;
    }
  }
}

// Revoke every refresh token of one user, for example after a password reset.
// Access tokens already issued stay valid until they expire. A login that is
// still running can add one more token. In a real token table, store the user's
// session_version with each token and compare it on refresh.
function revokeAllRefreshTokens(userId) {
  for (const entry of refreshTokens.values()) {
    if (entry.userId === userId) {
      entry.revoked = true;
    }
  }
}

// Login - returns both tokens
app.post('/auth/login', async (req, res) => {
  const { email, password } = req.body;

  // ... validation and password check ...

  const accessToken = generateAccessToken(user.id, ['read', 'write']);
  const { token: refreshToken } = generateRefreshToken(user.id);

  // Set refresh token as httpOnly cookie
  res.cookie('refreshToken', refreshToken, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000 // 7 days
  });

  // Return access token in response body
  res.json({ accessToken });
});

// Refresh endpoint with rotation + reuse detection
app.post('/auth/refresh', (req, res) => {
  const refreshToken = req.cookies.refreshToken;

  if (!refreshToken) {
    return res.status(401).json({ error: 'Refresh token required' });
  }

  let decoded;
  try {
    decoded = jwt.verify(refreshToken, REFRESH_TOKEN_SECRET, {
      issuer: ISSUER,
      audience: AUDIENCE,
      algorithms: ['HS256']
    });
  } catch (err) {
    return res.status(401).json({ error: 'Invalid refresh token' });
  }

  const stored = refreshTokens.get(decoded.tokenId);
  if (!stored || stored.revoked) {
    return res.status(401).json({ error: 'Token revoked' });
  }

  // REUSE DETECTION: if a previously-rotated refresh token is presented,
  // the family is compromised. Revoke every sibling immediately.
  if (stored.used) {
    revokeFamily(decoded.familyId);
    return res.status(401).json({ error: 'Token reuse detected; family revoked' });
  }

  stored.used = true;

  // Rotate: issue a new access + refresh in the same family.
  const newAccess = generateAccessToken(decoded.userId, ['read', 'write']);
  const { token: newRefresh } = generateRefreshToken(decoded.userId, decoded.familyId);

  res.cookie('refreshToken', newRefresh, {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production',
    sameSite: 'strict',
    maxAge: 7 * 24 * 60 * 60 * 1000
  });

  res.json({ accessToken: newAccess });
});

// Logout - revoke entire refresh-token family
app.post('/auth/logout', (req, res) => {
  const refreshToken = req.cookies.refreshToken;

  if (refreshToken) {
    try {
      const decoded = jwt.verify(refreshToken, REFRESH_TOKEN_SECRET, {
        issuer: ISSUER,
        audience: AUDIENCE,
        algorithms: ['HS256']
      });
      revokeFamily(decoded.familyId);
    } catch (err) {
      // Token invalid, no action needed
    }
  }

  res.clearCookie('refreshToken');
  res.json({ success: true });
});

// Auth middleware for protected routes.
//
// Scope of THIS sample: single-issuer private-token deployments using HS256
// (shared secret). It enforces iss / aud / exp / scope / pinned algorithm,
// the claim-level half of the Storm-0558 lesson.
//
// What this sample does NOT cover and you MUST add for multi-issuer / OIDC
// (Microsoft Entra ID / Auth0 / Cognito / etc.): the signing-key tenancy half. There:
// 1. Use a public-key algorithm (RS256, ES256, EdDSA), not HS256.
// 2. Resolve the issuer's JWKS at the issuer's well-known URL.
// 3. Pin which JWKS each trusted issuer is allowed to use, and reject any
//    token whose iss does not match the JWKS that signed it. Storm-0558's
//    proximate failure was OWA accepting a consumer-tenant key for an
//    enterprise-tenant token because the verifier did NOT enforce this
//    issuer-to-key-set binding.
// 4. Select the verifying key by the JWT's `kid`, but only from within
//    the pinned key set for that issuer.
function requireAuth(requiredScope) {
  return function (req, res, next) {
    const authHeader = req.headers.authorization;

    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return res.status(401).json({ error: 'Access token required' });
    }

    const token = authHeader.substring(7);

    let decoded;
    try {
      decoded = jwt.verify(token, ACCESS_TOKEN_SECRET, {
        issuer: ISSUER,
        audience: AUDIENCE,
        algorithms: ['HS256'] // pin algorithm; reject 'none' and unexpected algs
      });
    } catch (err) {
      if (err.name === 'TokenExpiredError') {
        return res.status(401).json({ error: 'Token expired', code: 'TOKEN_EXPIRED' });
      }
      return res.status(401).json({ error: 'Invalid token' });
    }

    if (decoded.type !== 'access') {
      return res.status(401).json({ error: 'Invalid token type' });
    }

    if (requiredScope) {
      const scopes = (decoded.scope || '').split(' ');
      if (!scopes.includes(requiredScope)) {
        return res.status(403).json({ error: 'Insufficient scope' });
      }
    }

    req.userId = decoded.userId;
    req.scopes = (decoded.scope || '').split(' ');
    next();
  };
}

// Usage: app.get('/api/admin', requireAuth('admin'), handler)
```

### Bound tokens for high-value APIs

Bearer tokens are stealable. For payments, healthcare, government, or any context where token theft is catastrophic, use sender-constrained tokens:

- **DPoP (RFC 9449, https://datatracker.ietf.org/doc/rfc9449/)**, client signs each request with a private key; the access token is bound to the public-key thumbprint (`cnf.jkt` claim). Token alone is useless without the key.
- **mTLS (RFC 8705, https://datatracker.ietf.org/doc/rfc8705/)**, token bound to the client certificate used in the TLS handshake (`cnf.x5t#S256` claim).

Both stop an attacker from replaying a stolen token without the private key.

### Frontend token handling

```javascript
// auth.js - Frontend token management

class AuthManager {
  constructor() {
    this.accessToken = null;
  }

  async login(email, password) {
    const response = await fetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include', // Important for cookies
      body: JSON.stringify({ email, password })
    });

    if (!response.ok) {
      throw new Error('Login failed');
    }

    const { accessToken } = await response.json();
    this.accessToken = accessToken;

    return true;
  }

  async refreshToken() {
    const response = await fetch('/auth/refresh', {
      method: 'POST',
      credentials: 'include'
    });

    if (!response.ok) {
      this.accessToken = null;
      throw new Error('Session expired');
    }

    const { accessToken } = await response.json();
    this.accessToken = accessToken;

    return accessToken;
  }

  async fetchWithAuth(url, options = {}) {
    if (!this.accessToken) {
      throw new Error('Not authenticated');
    }

    const response = await fetch(url, {
      ...options,
      headers: {
        ...options.headers,
        'Authorization': `Bearer ${this.accessToken}`
      }
    });

    // If token expired, try to refresh and retry
    if (response.status === 401) {
      const body = await response.json();

      if (body.code === 'TOKEN_EXPIRED') {
        await this.refreshToken();

        // Retry original request
        return fetch(url, {
          ...options,
          headers: {
            ...options.headers,
            'Authorization': `Bearer ${this.accessToken}`
          }
        });
      }
    }

    return response;
  }

  async logout() {
    await fetch('/auth/logout', {
      method: 'POST',
      credentials: 'include'
    });

    this.accessToken = null;
  }
}

export const auth = new AuthManager();
```

Don't store access tokens in `localStorage`, they're readable by any XSS payload. In-memory (as above) plus an httpOnly refresh cookie is the standard shape. A page reload clears the in-memory token, so call `/auth/refresh` on startup. If two tabs refresh at the same time, reuse detection revokes the family: coordinate refreshes with the Web Locks API, or allow a short grace period for the token just rotated.

## Passkeys / WebAuthn

Recommended libraries:

- **Node:** `@simplewebauthn/server` (current 14.2.1, needs Node 22 or later). Companion browser package: `@simplewebauthn/browser` (current 14.2.0). Server versions before 14.0.2 have two certificate-revocation advisories, GHSA-2g3p-m8c9-hhwh and GHSA-j3h4-m3m2-7p7j.
- **Python:** `webauthn` on PyPI (current 3.1.0). Note: the GitHub repo is `duo-labs/py_webauthn`, but the install command is `pip install webauthn`, the PyPI package name is `webauthn`, NOT `py_webauthn`.

### Registration ceremony

```javascript
// Node, @simplewebauthn/server
const {
  generateRegistrationOptions,
  verifyRegistrationResponse,
} = require('@simplewebauthn/server');

const RP_ID = 'yourapp.com';                  // your effective domain
const RP_NAME = 'YourApp';
const ORIGIN = 'https://yourapp.com';

// 1. Server: build options for the browser
app.post('/auth/passkey/register/options', requireAuth(), async (req, res) => {
  const user = await db.query('SELECT id, email, name FROM users WHERE id = $1', [req.userId]);
  const existing = await db.query(
    'SELECT credential_id, transports FROM passkeys WHERE user_id = $1',
    [req.userId]
  );

  const options = await generateRegistrationOptions({
    rpName: RP_NAME,
    rpID: RP_ID,
    userID: Buffer.from(String(user.rows[0].id)),
    userName: user.rows[0].email,
    userDisplayName: user.rows[0].name,
    attestationType: 'none',
    excludeCredentials: existing.rows.map(c => ({
      id: c.credential_id,
      transports: c.transports || undefined,
    })),
    authenticatorSelection: {
      residentKey: 'preferred',           // discoverable credentials enable conditional UI
      userVerification: 'preferred',
    },
  });

  // Store challenge for the verify step (Redis with short TTL)
  await redisClient.setEx(
    `webauthn:reg:${req.userId}`,
    300,
    options.challenge
  );

  res.json(options);
});

// 2. Server: verify what the browser returned
app.post('/auth/passkey/register/verify', requireAuth(), async (req, res) => {
  // getDel makes the challenge single-use, whether or not verification passes
  const expectedChallenge = await redisClient.getDel(`webauthn:reg:${req.userId}`);
  if (!expectedChallenge) {
    return res.status(400).json({ error: 'Challenge expired' });
  }

  let verification;
  try {
    verification = await verifyRegistrationResponse({
      response: req.body,
      expectedChallenge,
      expectedOrigin: ORIGIN,
      expectedRPID: RP_ID,
      requireUserVerification: false,
    });
  } catch (err) {
    return res.status(400).json({ error: err.message });
  }

  if (!verification.verified || !verification.registrationInfo) {
    return res.status(400).json({ error: 'Registration not verified' });
  }

  const { credential, credentialBackedUp, credentialDeviceType } =
    verification.registrationInfo;

  await db.query(
    `INSERT INTO passkeys
     (user_id, credential_id, public_key, counter, transports, device_type, backed_up)
     VALUES ($1, $2, $3, $4, $5, $6, $7)`,
    [
      req.userId,
      credential.id,
      credential.publicKey,
      credential.counter,
      req.body.response?.transports || null,
      credentialDeviceType,
      credentialBackedUp,
    ]
  );

  res.json({ verified: true });
});
```

Install and bundle the browser helper locally. Commit the lockfile and generated
asset, and verify its checksum during deployment. If the module code remains
inline as in the examples below, generate a fresh nonce for every response and
send a CSP such as `script-src 'self' 'nonce-{{CSP_NONCE}}'`; replace the
placeholder in both the header and tag, and never reuse a nonce. Alternatively,
move the module code into a same-origin external file and use `script-src
'self'` without a nonce. A remote module graph cannot be secured by adding SRI
to only its first import.

```bash
npm install --save-exact @simplewebauthn/browser@14.2.0
npm install --save-dev --save-exact esbuild@0.28.2
npm ci
mkdir -p public/vendor
npx esbuild @simplewebauthn/browser --bundle --format=esm --platform=browser \
  --outfile=public/vendor/simplewebauthn-browser-14.2.0.mjs
sha256sum public/vendor/simplewebauthn-browser-14.2.0.mjs \
  > public/vendor/SHA256SUMS
sha256sum -c public/vendor/SHA256SUMS
```

```html
<!-- Browser, local @simplewebauthn/browser bundle -->
<script type="module" nonce="{{CSP_NONCE}}">
  import { startRegistration }
    from '/vendor/simplewebauthn-browser-14.2.0.mjs';

  async function enrollPasskey() {
    const optsRes = await fetch('/auth/passkey/register/options', { method: 'POST', credentials: 'include' });
    const options = await optsRes.json();

    const attResp = await startRegistration({ optionsJSON: options });

    const verRes = await fetch('/auth/passkey/register/verify', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(attResp),
    });
    return verRes.json();
  }

  document.getElementById('enroll').addEventListener('click', enrollPasskey);
</script>
```

### Authentication ceremony (with conditional UI)

Conditional UI lets the browser surface passkeys directly inside the username autofill dropdown, the user picks a passkey from the same UI they'd use to autofill an email.

```javascript
// Node, server side
const {
  generateAuthenticationOptions,
  verifyAuthenticationResponse,
} = require('@simplewebauthn/server');

app.post('/auth/passkey/login/options', async (req, res) => {
  const options = await generateAuthenticationOptions({
    rpID: RP_ID,
    userVerification: 'preferred',
    // allowCredentials omitted → discoverable credentials → conditional UI works
  });

  // Tie the challenge to a temporary session marker
  const challengeId = crypto.randomBytes(16).toString('hex');
  await redisClient.setEx(`webauthn:auth:${challengeId}`, 300, options.challenge);
  res.json({ options, challengeId });
});

app.post('/auth/passkey/login/verify', async (req, res) => {
  const { challengeId, response } = req.body;
  // Single use: without getDel, a captured response can be replayed until the
  // challenge expires. Synced passkeys report counter 0, so the counter check
  // does not catch that.
  const expectedChallenge = await redisClient.getDel(`webauthn:auth:${challengeId}`);

  if (!expectedChallenge) {
    return res.status(400).json({ error: 'Challenge expired' });
  }

  const credentialId = response.id;
  const stored = await db.query(
    `SELECT p.user_id, p.public_key, p.counter, p.transports, u.session_version
     FROM passkeys p JOIN users u ON u.id = p.user_id WHERE p.credential_id = $1`,
    [credentialId]
  );
  if (stored.rows.length === 0) {
    return res.status(401).json({ error: 'Unknown credential' });
  }

  let verification;
  try {
    verification = await verifyAuthenticationResponse({
      response,
      expectedChallenge,
      expectedOrigin: ORIGIN,
      expectedRPID: RP_ID,
      credential: {
        id: credentialId,
        publicKey: stored.rows[0].public_key,
        counter: Number(stored.rows[0].counter), // node-postgres returns BIGINT as a string
        transports: stored.rows[0].transports || undefined,
      },
      // Set to true (and userVerification: 'required' in the options) when the
      // passkey must count as two factors.
      requireUserVerification: false,
    });
  } catch (err) {
    return res.status(401).json({ error: err.message });
  }

  if (!verification.verified) {
    return res.status(401).json({ error: 'Authentication not verified' });
  }

  // Persist new counter
  await db.query(
    `UPDATE passkeys SET counter = $1, last_used_at = NOW() WHERE credential_id = $2`,
    [verification.authenticationInfo.newCounter, credentialId]
  );

  // Issue session/tokens as usual
  req.session.regenerate((err) => {
    if (err) {
      return res.status(500).json({ error: 'Session error' });
    }
    req.session.userId = stored.rows[0].user_id;
    req.session.version = stored.rows[0].session_version;
    req.session.createdAt = Date.now();
    res.json({ verified: true });
  });
});
```

```html
<!-- Browser, discoverable credential + conditional UI -->
<input type="email" name="email" autocomplete="username webauthn">
<script type="module" nonce="{{CSP_NONCE}}">
  import { startAuthentication, browserSupportsWebAuthnAutofill }
    from '/vendor/simplewebauthn-browser-14.2.0.mjs';

  if (await browserSupportsWebAuthnAutofill()) {
    const optsRes = await fetch('/auth/passkey/login/options', { method: 'POST' });
    const { options, challengeId } = await optsRes.json();

    const authResp = await startAuthentication({
      optionsJSON: options,
      useBrowserAutofill: true, // conditional UI
    });

    const verRes = await fetch('/auth/passkey/login/verify', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ challengeId, response: authResp }),
    });
    if (verRes.ok) location.href = '/dashboard';
  }
</script>
```

### WebAuthn L3 signal methods

L3 adds `PublicKeyCredential` static methods so the relying party can keep syncable passkeys aligned with server state without forcing a re-enrollment:

- `signalUnknownCredential({ rpId, credentialId })`, call after a verify attempt against a credential the server no longer knows about. The authenticator hides it from the user's account-picker UI.
- `signalAllAcceptedCredentials({ rpId, userId, allAcceptedCredentialIds })`, call after the server's credential list changes (revoke, enroll). The authenticator prunes anything not on the list.
- `signalCurrentUserDetails({ rpId, userId, name, displayName })`, call after profile changes. The authenticator updates labels in the picker UI.

These are advisory and best-effort; treat them as housekeeping, not security boundaries. `@simplewebauthn/browser` 14 wraps all three in one `sendSignal()` method.

### When to use `webauthn` (Python)

```python
# pip install webauthn   # PyPI package name is `webauthn`, NOT py_webauthn
from webauthn import (
    generate_registration_options,
    verify_registration_response,
    generate_authentication_options,
    verify_authentication_response,
)
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

RP_ID = "yourapp.com"
RP_NAME = "YourApp"
ORIGIN = "https://yourapp.com"

options = generate_registration_options(
    rp_id=RP_ID,
    rp_name=RP_NAME,
    user_id=str(user_id).encode(),
    user_name=user_email,
    authenticator_selection=AuthenticatorSelectionCriteria(
        resident_key=ResidentKeyRequirement.PREFERRED,
        user_verification=UserVerificationRequirement.PREFERRED,
    ),
)
```

## Password reset flow

### Secure implementation

```javascript
const crypto = require('crypto');

// Request password reset
app.post('/auth/forgot-password', async (req, res) => {
  const { email } = req.body;

  // Always return success to prevent email enumeration
  res.json({ message: 'If an account exists, a reset link has been sent.' });

  // Find user (async, after response)
  const result = await db.query(
    'SELECT id FROM users WHERE email = $1',
    [email.toLowerCase()]
  );

  if (result.rows.length === 0) {
    return; // User doesn't exist, but don't reveal that
  }

  const user = result.rows[0];

  // Generate secure token
  const token = crypto.randomBytes(32).toString('hex');
  const tokenHash = crypto.createHash('sha256').update(token).digest('hex');
  const expiresAt = new Date(Date.now() + 3600000); // 1 hour

  // Store hashed token (not plain token)
  await db.query(
    'INSERT INTO password_resets (user_id, token_hash, expires_at) VALUES ($1, $2, $3)',
    [user.id, tokenHash, expiresAt]
  );

  // Send email with plain token
  const resetUrl = `https://yourapp.com/reset-password?token=${token}`;
  await sendEmail(email, 'Password Reset', `Reset your password: ${resetUrl}`);
});

// Reset password
app.post('/auth/reset-password', async (req, res) => {
  const { token, newPassword } = req.body;

  if (!token || !newPassword) {
    return res.status(400).json({ error: 'Token and new password required' });
  }

  // NIST 800-63B-4: 15-char minimum
  if ([...newPassword].length < 15) {
    return res.status(400).json({ error: 'Password must be at least 15 characters' });
  }

  if (await isPwned(newPassword)) {
    return res.status(400).json({ error: 'This password has appeared in a known breach. Choose a different one.' });
  }

  // Hash the provided token to compare with stored hash
  const tokenHash = crypto.createHash('sha256').update(token).digest('hex');

  // Check the token first, so a bad token does not cost a slow hash
  const valid = await db.query(
    `SELECT 1 FROM password_resets
     WHERE token_hash = $1 AND expires_at > NOW() AND used = false`,
    [tokenHash]
  );
  if (valid.rows.length === 0) {
    return res.status(400).json({ error: 'Invalid or expired token' });
  }

  const hashedPassword = await argon2.hash(newPassword, ARGON2_OPTS);

  // Claim the token and store the password in one statement. Two requests
  // cannot both use the token, and a failure leaves the token usable.
  const result = await db.query(
    `WITH claimed AS (
       UPDATE password_resets SET used = true
       WHERE token_hash = $1 AND expires_at > NOW() AND used = false
       RETURNING user_id
     )
     UPDATE users SET password_hash = $2 FROM claimed
     WHERE users.id = claimed.user_id
     RETURNING users.id`,
    [tokenHash, hashedPassword]
  );

  if (result.rows.length === 0) {
    return res.status(400).json({ error: 'Invalid or expired token' });
  }

  const userId = result.rows[0].id;

  // End all existing sessions (helper in the session recipe). With the JWT
  // recipe, also call revokeAllRefreshTokens(userId). Keep this call as well,
  // because it raises the session_version that a refresh must compare.
  await revokeAllSessions(userId);

  res.json({ success: true });
});
```

## OAuth 2.1 (with Google example)

OAuth 2.1 is still an Internet-Draft: `draft-ietf-oauth-v2-1-18`, dated 2026-12-11 (https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/). For a published standard, cite RFC 9700, Best Current Practice for OAuth 2.0 Security (https://datatracker.ietf.org/doc/rfc9700/). Design to the 2.1 baseline.

### What 2.1 requires (and removes)

- **PKCE for all clients.** Use S256. The draft allows one narrow exception for confidential clients that use the OpenID Connect `nonce`.
- **Exact-string redirect-URI matching.** No prefix or wildcard matching.
- **No implicit grant (`response_type=token`).** Use authorization code with PKCE.
- **No Resource Owner Password Credentials (ROPC).** First-party login flows go through the authorization endpoint.
- **Bearer tokens never in URL query strings.** Always Authorization header.

### Server-side code-with-PKCE flow (Google)

```javascript
const { OAuth2Client } = require('google-auth-library');
const crypto = require('crypto');

const oauth2Client = new OAuth2Client(
  process.env.GOOGLE_CLIENT_ID,
  process.env.GOOGLE_CLIENT_SECRET,
  process.env.GOOGLE_REDIRECT_URI
);

function pkcePair() {
  const verifier = crypto.randomBytes(32).toString('base64url');
  const challenge = crypto.createHash('sha256').update(verifier).digest('base64url');
  return { verifier, challenge };
}

// Step 1: Redirect to Google
app.get('/auth/google', (req, res) => {
  const state = crypto.randomBytes(32).toString('hex');
  const { verifier, challenge } = pkcePair();

  req.session.oauthState = state;
  req.session.oauthVerifier = verifier;

  const authUrl = oauth2Client.generateAuthUrl({
    access_type: 'offline',
    scope: ['openid', 'email', 'profile'],
    state,
    prompt: 'consent',
    code_challenge: challenge,
    code_challenge_method: 'S256',
  });

  res.redirect(authUrl);
});

// Step 2: Handle callback
app.get('/auth/google/callback', async (req, res) => {
  const { code, state } = req.query;

  // Verify state to prevent CSRF
  if (!state || state !== req.session.oauthState) {
    return res.status(400).send('Invalid state parameter');
  }

  const verifier = req.session.oauthVerifier;
  delete req.session.oauthState;
  delete req.session.oauthVerifier;

  if (!verifier) {
    return res.status(400).send('Missing PKCE verifier');
  }

  try {
    // Exchange code for tokens, include the PKCE verifier
    const { tokens } = await oauth2Client.getToken({
      code,
      codeVerifier: verifier,
    });
    oauth2Client.setCredentials(tokens);

    // verifyIdToken checks the signature, expiry, issuer, and this audience
    const ticket = await oauth2Client.verifyIdToken({
      idToken: tokens.id_token,
      audience: process.env.GOOGLE_CLIENT_ID,
    });

    const payload = ticket.getPayload();
    const { sub: googleId, email, name, picture } = payload;

    // Find or create user. Key on `sub`. Do not link to an existing password
    // account by email alone, and check payload.email_verified before you use it.
    let user = await db.query(
      'SELECT id, session_version FROM users WHERE google_id = $1', [googleId]);

    if (user.rows.length === 0) {
      user = await db.query(
        `INSERT INTO users (google_id, email, name, avatar_url)
         VALUES ($1, $2, $3, $4) RETURNING id, session_version`,
        [googleId, email, name, picture]
      );
    }

    // Create session
    req.session.regenerate((err) => {
      if (err) {
        return res.status(500).send('Session error');
      }
      req.session.userId = user.rows[0].id;
      req.session.version = user.rows[0].session_version;
      req.session.createdAt = Date.now();
      res.redirect('/dashboard');
    });

  } catch (error) {
    console.error('OAuth error:', error);
    res.status(400).send('Authentication failed');
  }
});
```

The same pattern applies to any OAuth 2.1 / OIDC provider, substitute issuer, client, scopes, and the userinfo lookup. Confirm exact-string redirect URIs in the provider console match what your server sends.

## MFA (passkey-first)

CISA "Implementing Phishing-Resistant MFA" (2022-10-31; https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf) ranks factor strength:

- **Phishing-resistant tier:** FIDO2 / WebAuthn (passkeys), PKI smartcards (PIV/CAC). NIST AAL3 also needs a non-exportable key, so synced passkeys stop at AAL2.
- **AAL2-acceptable, not phishing-resistant:** App-based push with number matching, TOTP via authenticator app.
- **Restricted, last resort:** SMS / voice OTP. NIST 800-63B-4 restricts authentication over the phone network (sections 3.1.3.3 and 3.2.9).

**Don't add SMS as a new factor.** Migrate users off it where you can.

### Passkey-as-second-factor

If passwords are still your first factor, a registered passkey is the strongest second factor available. The registration and authentication ceremonies in the Passkeys / WebAuthn section above work unchanged, gate `/auth/login` on a successful passkey verify after password verify.

### TOTP (still valid for AAL2)

This sample uses `otplib` 13. The older `speakeasy` package has had no release since January 2016, so replace it.

```javascript
const { generateSecret, generateURI, verify } = require('otplib');
const QRCode = require('qrcode');

// Accept a code from the previous 30 seconds, and never accept one twice.
// NIST 800-63B-4 requires each one-time password to be used only once.
async function checkTotp(secret, token, lastTimeStep) {
  if (!/^\d{6}$/.test(token || '')) return { valid: false };
  return verify({
    secret,
    token,
    epochTolerance: [30, 0],
    afterTimeStep: lastTimeStep ?? undefined
  });
}

// Enable MFA for user
app.post('/auth/mfa/enable', requireAuth(), async (req, res) => {
  // Generate secret
  const secret = generateSecret();
  const otpauthUrl = generateURI({
    issuer: 'YourApp',
    label: req.user.email,
    secret
  });

  // Store secret (encrypted) temporarily until verified
  await db.query(
    'UPDATE users SET mfa_secret_temp = $1 WHERE id = $2',
    [encrypt(secret), req.userId]
  );

  // Generate QR code
  const qrCode = await QRCode.toDataURL(otpauthUrl);

  res.json({
    secret, // For manual entry when the QR code cannot be scanned
    qrCode: qrCode
  });
});

// Verify and activate MFA
app.post('/auth/mfa/verify', requireAuth(), async (req, res) => {
  const { code } = req.body;

  const result = await db.query(
    'SELECT mfa_secret_temp FROM users WHERE id = $1',
    [req.userId]
  );

  const secret = decrypt(result.rows[0].mfa_secret_temp);

  const check = await checkTotp(secret, code, null);

  if (!check.valid) {
    return res.status(400).json({ error: 'Invalid code' });
  }

  // Move secret from temp to permanent
  await db.query(
    `UPDATE users SET mfa_secret = mfa_secret_temp, mfa_secret_temp = NULL,
     mfa_enabled = true, mfa_last_step = $2 WHERE id = $1`,
    [req.userId, check.timeStep]
  );

  res.json({ success: true });
});

// Login with MFA
app.post('/auth/login', async (req, res) => {
  const { email, password, mfaCode } = req.body;

  // ... verify email/password first ...

  if (user.mfa_enabled) {
    if (!mfaCode) {
      return res.status(401).json({
        error: 'MFA code required',
        requiresMfa: true
      });
    }

    const check = await checkTotp(
      decrypt(user.mfa_secret), mfaCode, Number(user.mfa_last_step));

    if (!check.valid) {
      return res.status(401).json({ error: 'Invalid MFA code' });
    }

    // Record the step. No row back means a parallel request used this code.
    // COALESCE covers accounts that enrolled before this column existed.
    const claimed = await db.query(
      `UPDATE users SET mfa_last_step = $1
       WHERE id = $2 AND COALESCE(mfa_last_step, 0) < $1 RETURNING id`,
      [check.timeStep, user.id]
    );
    if (claimed.rows.length === 0) {
      return res.status(401).json({ error: 'Invalid MFA code' });
    }
  }

  // ... create session/token ...
});
```

### SMS: don't add it as a new factor

If you already have SMS in production, plan its retirement. Snowflake (see breach lessons) and the broader SIM-swap landscape make SMS a liability, not a safeguard. NIST 800-63B-4 restricts it; CISA recommends moving off it.

## Common breach lessons

Vignettes anchoring patterns to actual incidents. Each is a 2-3 sentence summary plus the lesson encoded in the recipes above.

### Change Healthcare ransomware (Feb 2024)

Attackers used compromised credentials on a Citrix remote-access portal that lacked MFA. Disruption ran for weeks; UnitedHealth Group disclosed an approximately $22M ransom and later estimated that about 192.7 million people were affected, the figure on the HHS Office for Civil Rights breach portal. See the UnitedHealth Group RCA at https://www.unitedhealthgroup.com/newsroom/2024/2024-04-22-uhg-update-on-change-healthcare-cyberattack.html.

**Lesson:** MFA on every remote-access portal, VPN, Citrix, RDP gateway, jump host, not just user-facing apps. The "internal" portal is the one attackers target precisely because it's less guarded.

### Snowflake / UNC5537 (Apr-Jun 2024)

Approximately 165 customer tenants were breached because Snowflake's MFA was opt-in per tenant; attackers used infostealer-harvested credentials against accounts with no second factor. Mandiant's writeup is at https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion. Snowflake made MFA the default for new accounts in October 2024 and scheduled the end of password-only sign-in for all users for August through October 2026 (https://docs.snowflake.com/en/user-guide/security-mfa-rollout).

**Lesson:** MFA must default to ON, not opt-in. If your customers can disable it, attackers will find the ones who did.

### Storm-0558 (CSRB review, 2024-04)

A Microsoft consumer signing key was compromised; attackers forged Azure AD tokens and accessed enterprise OWA mailboxes. The proximate failure was that OWA's token-validation library accepted a consumer-key-signed token for enterprise mailboxes, it skipped scope, issuer, and signing-key tenancy validation. CSRB report: https://www.cisa.gov/resources-tools/resources/CSRB-Review-Summer-2023-MEO-Intrusion. (Microsoft's MSRC postmortem URL is decommissioned.)

**Lesson:** Validate every claim every time, issuer, audience, scope, expiration, pinned algorithm. AND for multi-issuer / OIDC deployments, validate signing-key tenancy: pin which JWKS each trusted issuer is allowed to use, and never select a verifying key from a different issuer's set, even if the `kid` matches. The JWT recipe above bakes in `iss` / `aud` / `scope` / pinned algorithm, that's the claim-level half of the lesson and covers single-issuer private-token deployments. The signing-key tenancy half (JWKS resolution and issuer-to-key-set binding) is not in the sample; see the comment block above the `requireAuth` function for what to add when accepting tokens from multiple tenants.

### Okta HAR breach (Oct 2023)

Customers uploaded HAR (HTTP Archive) debug files to Okta support; the files contained live session tokens. Five customer sessions were hijacked. Per Okta's writeup at https://sec.okta.com/articles/harfiles/.

**Lesson:** Sanitize session tokens and other bearer credentials at log boundaries. HAR uploads, error reports, debug dumps, strip Authorization headers, set-cookie, and known token-shaped values before they leave the user's browser.

### 23andMe credential stuffing (Oct 2023, settled 2024)

Attackers credential-stuffed approximately 14,000 accounts using passwords reused from other breaches, then traversed the DNA Relatives social graph to expose data on roughly 6.9 million users.

**Lesson:** Per-account read quotas on relationship and graph endpoints, not just per-IP rate limits. A single compromised account should not be able to enumerate the social graph faster than a human user reasonably would. Pwned-password screening (HIBP) at registration and password-reset blocks the inbound vector entirely.

## Security considerations checklist

NIST AAL terminology in parentheses where relevant.

### Password storage
- [ ] Default is argon2id with one of OWASP's 5 equivalent profiles (m=47104/t=1, m=19456/t=2, m=12288/t=3, m=9216/t=4, m=7168/t=5; all p=1)
- [ ] bcrypt only on legacy systems: cost 10 minimum, inputs over 72 bytes rejected, no unpeppered pre-hash
- [ ] PBKDF2 only when FIPS-140 compliance is required
- [ ] Never storing plain-text passwords
- [ ] Never logging passwords (including in error handlers)

### Password policy (NIST SP 800-63B-4)
- [ ] 15-character minimum for single-factor; 8-char minimum for multi-factor
- [ ] 64-character minimum maximum (verifier accepts at least 64)
- [ ] No composition rules ("SHALL NOT impose")
- [ ] Unicode and paste allowed
- [ ] No periodic rotation
- [ ] Verifier checks against breach blocklist (HIBP k-anonymity or equivalent)

### Session management
- [ ] Sessions stored server-side (not just in cookies)
- [ ] Session IDs are cryptographically random
- [ ] Sessions regenerated on login AND on privilege change
- [ ] Sessions invalidated on logout AND on password reset
- [ ] Sessions have a maximum lifetime
- [ ] Cookies set `httpOnly`, `secure` in prod, `sameSite=lax` or stricter

### JWT security
- [ ] Short access-token lifetime (15 min or less)
- [ ] Refresh tokens stored as httpOnly cookies
- [ ] Refresh-token rotation with reuse detection (rotated token used twice → revoke entire family)
- [ ] Token revocation mechanism exists
- [ ] Secrets are at least 256 bits
- [ ] Full validation on every request: issuer, audience, expiration, scope, algorithm pinned (no `alg=none`), signing-key tenancy (Storm-0558)
- [ ] Bound tokens (DPoP per RFC 9449 or mTLS per RFC 8705) for high-value APIs

### Passkeys / WebAuthn
- [ ] Registration ceremony validates challenge, origin, and RP ID
- [ ] Authentication ceremony validates challenge, origin, RP ID, and signature counter
- [ ] Discoverable credentials enabled (`residentKey: 'preferred'`) for conditional UI
- [ ] WebAuthn L3 signal methods called when server credential state changes
- [ ] Challenges are single-use and deleted when read

### MFA (CISA tier ranks)
- [ ] Phishing-resistant tier with a non-exportable key (hardware FIDO2 key, PIV/CAC) for AAL3 contexts
- [ ] App-based push with number matching or TOTP for AAL2
- [ ] TOTP codes accepted once only
- [ ] No new SMS factors; migrate existing users off SMS
- [ ] MFA defaults to ON, not opt-in (Snowflake lesson)
- [ ] MFA enforced on every remote-access portal (Change Healthcare lesson)

### OAuth 2.1
- [ ] PKCE with S256 on all clients, including confidential
- [ ] Exact-string redirect-URI matching
- [ ] No implicit or ROPC grants
- [ ] State parameter validated on callback
- [ ] `id_token` audience and issuer validated

### Rate limiting
- [ ] Login attempts limited per IP and per account
- [ ] Account lockout after N failures
- [ ] Password reset requests limited
- [ ] MFA verification attempts limited
- [ ] Per-account quotas on relationship / graph endpoints (23andMe lesson)

### CSRF protection
- [ ] SameSite cookie attribute set
- [ ] CSRF tokens for state-changing operations
- [ ] OAuth state parameter verified

### Information disclosure
- [ ] Same error messages for valid / invalid users
- [ ] Timing attacks mitigated (dummy hash compare on missing user)
- [ ] No user enumeration via registration / reset
- [ ] Bearer tokens stripped from log boundaries (Okta HAR lesson)
