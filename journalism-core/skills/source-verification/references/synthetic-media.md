## Detecting AI-generated and synthetic media

Do not rely on the naked eye or on one detector to find high-end synthetic media. The Tow Center's [2025 guide](https://www.cjr.org/tow_center/what-journalists-should-know-about-deepfake-detection-technology-in-2025-a-non-technical-guide.php) says the technology behind detection tools "has largely not kept up with the rapid advance of diffusion models." Treat a tool's verdict as one input, not a ruling.

The verification stack has two layers, **provenance** (was this content cryptographically signed when created?) and **detection** (does it look or sound generated?). Provenance is the stronger signal when present, but its absence doesn't mean fake.

Product and service details below were checked December 29, 2026.

### Layer 1, Content Credentials (C2PA) provenance check

The Coalition for Content Provenance and Authenticity (C2PA) standard puts cryptographic manifests inside image, audio, and video files that describe their origin and edit history. The current specification is [2.5](https://spec.c2pa.org/specifications/specifications/2.5/index.html) (October 2026).

**Where credentials come from:**

- **Image generators.** OpenAI images carry Credentials and a SynthID watermark. Google's Gemini images carry both too. Adobe Firefly, Photoshop, and Lightroom, and Microsoft's image tools write Credentials.
- **Cameras.** Some Leica, Sony, and Canon models sign at capture, often only after the owner activates a license or a firmware feature. Canon's service for news organizations started in May 2026. Do not assume that a photo from a listed model is signed.
- **Phones.** Google Pixel 10 signs photos in the camera app. Some Samsung phones add Credentials to AI-edited images, not to ordinary photos.
- **Nikon Z6 III.** Nikon suspended its service in September 2025 after a signing flaw and said it would revoke the certificates. The last report found (February 2026) had it still suspended. Do not trust a credential from this model without confirmation from Nikon.

**Verification tool:** drop the file at **`verify.contentauthenticity.org`** to read its manifest, signer, edit history, and any AI involvement. (`contentcredentials.org/verify` leads to the same tool.) Do not upload a confidential file; read it on your own machine with `c2patool` instead.

**An unknown signer is not a fake.** The official C2PA trust list replaced an interim list that was frozen on January 1, 2026. A verification tool can lag behind, so a new, legitimate signer may show as unrecognized. Record the signer's name and check it with the organization.

**Hard binding vs soft binding.** Hard binding embeds a SHA-256 hash of the content in the signed manifest, any pixel change invalidates it (strong integrity, brittle to re-encoding). Soft binding stores a perceptual fingerprint or invisible watermark in a manifest repository, survives screenshots and transcoding but offers weaker integrity guarantees. Soft binding lets you *recover* a manifest after metadata stripping.

**Known limitations.**

- Screenshots strip hard-binding manifests entirely.
- Many social platforms strip metadata on upload. LinkedIn shows Credentials on some images. Test a platform before you rely on it.
- Absence of Credentials does **not** mean fake. Most camera and phone images in circulation today are unsigned.
- Signing-key compromise is a real attack vector (Nikon 2025). A "valid signature" can be undermined by upstream breaches.

### Layer 2, Automated detection tools

| Tool | Access | Use |
|---|---|---|
| **Hive AI** (`thehive.ai`) | Paid API | Image, video, audio, high volume |
| **Reality Defender** (`realitydefender.com`) | Free tier: 50 image scans a month; paid for audio and video | Image, video, audio in one API |
| **AI or Not** (`aiornot.com`) | Free tier and paid | Fast first look at images. Not authoritative |
| **Sensity AI** (`sensity.ai`) | Enterprise price | Forensic reports |
| **DeepFake-o-Meter** (University at Buffalo) | Free, academic | Several detectors on one file. Confirm that it responds before you plan around it |
| **TrueMedia.org** | Closed in January 2025; now at Georgetown University, with beta access by request | Ask for access before you need it |

Most of these tools upload your file to an outside service. Do not send confidential or graphic source material without approval from an editor.

**Single-tool verdicts are not enough.** Run at least two detectors and treat disagreement as a signal to escalate to deeper analysis or source contact.

### Layer 3, Detection by eye and ear

Older signs such as extra fingers, odd ears, and asymmetric pupils are largely gone from current generators. What can still leak:

- **Boundary regions.** Hairlines, ear edges, tooth boundaries, glasses-to-skin transitions, sub-pixel inconsistency on careful inspection.
- **Lighting and shadow physics.** Highlights that don't match scene light direction; cast shadows missing or contradictory.
- **Eye reflection mismatches.** Left and right catchlights inconsistent with the scene.
- **Audio-video desync.** Phoneme-to-lip alignment drifts over multi-second clips.
- **Skin texture.** Waxy or over-smooth in places; noise pattern uniform across the frame instead of varying with surface.
- **Voice clones.** Breath placement, plosive consonants, and room tone can still give a clone away. Researcher Siwei Lyu [wrote in December 2025](https://fortune.com/2025/12/27/2026-deepfakes-outlook-forecast/) that cloned voices now pass as real to ordinary listeners. Assume that voice-only verification fails: call back on a number you already have.

Detection-by-eye is **unreliable on its own**. Use it for triage and to decide whether to escalate, never as the final ruling.

### The verification workflow for suspect media

1. **Check Content Credentials first.** Drop the file at `verify.contentauthenticity.org`. A valid manifest from a known signer is a strong positive provenance signal. Absence proves nothing.
2. **Reverse image search.** Google Lens, TinEye, Yandex (still strongest for faces). Find earliest known appearance.
3. **Run two automated detectors.** Hive + Reality Defender for image; AI or Not for fast triage. Disagreement between detectors means escalate.
4. **Frame-by-frame and audio analysis.** For video, check boundary artifacts and lip sync. For audio, examine spectrogram, breath patterns, and room-tone uniformity.
5. **Reach the source.** Direct contact remains the highest-confidence step. C2PA tells you who *signed*; it doesn't tell you who *witnessed*.
