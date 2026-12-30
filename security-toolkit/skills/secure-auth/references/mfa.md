## MFA (passkey-first)

CISA "Implementing Phishing-Resistant MFA" (2022-10-31; https://www.cisa.gov/sites/default/files/publications/fact-sheet-implementing-phishing-resistant-mfa-508c.pdf) ranks factor strength:

- **Phishing-resistant tier:** FIDO2 / WebAuthn (passkeys), PKI smartcards (PIV/CAC). NIST AAL3 also needs a non-exportable key, so synced passkeys stop at AAL2.
- **AAL2-acceptable, not phishing-resistant:** App-based push with number matching, TOTP via authenticator app.
- **Restricted, last resort:** SMS / voice OTP. NIST 800-63B-4 restricts authentication over the phone network (sections 3.1.3.3 and 3.2.9).

**Don't add SMS as a new factor.** Migrate users off it where you can.

### Passkey-as-second-factor

If passwords are still your first factor, a registered passkey is the strongest second factor available. The registration and authentication ceremonies in `references/passkeys.md` work unchanged, gate `/auth/login` on a successful passkey verify after password verify.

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

If you already have SMS in production, plan its retirement. Snowflake (see the breach lessons in SKILL.md) and the broader SIM-swap landscape make SMS a liability, not a safeguard. NIST 800-63B-4 restricts it; CISA recommends moving off it.
