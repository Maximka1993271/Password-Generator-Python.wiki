# Technical Documentation: SecurePassPro v3.9

## 1. Entropy Engine

The application uses Shannon's formula for measuring information entropy ($H$):

$$H = L \cdot \log_2(N)$$

**Parameters:**
- $L$: Actual password length (4-64 characters)
- $N$: Alphabet size (character set after exclusions)

---

## 2. Visual Security Scale

The app interprets bit complexity into a 5‑star rating system:

| Entropy | Stars | Color | Assessment |
|---------|-------|-------|-------------|
| $H < 40$ | ★☆☆☆☆ | 🔴 Red | Weak — seconds to crack |
| $40 \le H < 60$ | ★★★☆☆ | 🟠 Orange | Medium — days to crack |
| $60 \le H < 80$ | ★★★★☆ | 🟡 Gold | Medium — years to crack |
| $H \ge 80$ | ★★★★★ | 🟢 Green | Strong — centuries to crack |

---

## 3. Brute-Force Estimation

The algorithm estimates brute-force time based on **100 billion hashes/second** (modern GPU cluster).

**Time categories:**
- ⚡ Seconds — Critical risk
- 📅 Days — High risk  
- 📆 Years — Moderate risk
- 🏛️ Centuries — Secure

---

## 4. Cryptographic Core

**Primary source of randomness:** `secrets` library (Python's CSPRNG)

**Key properties:**
- ✅ Based on OS entropy (hardware noise, interrupt timings)
- ✅ Cryptographically secure — unpredictable even with partial state
- ✅ `random` module **NOT** used anywhere
- ✅ `secrets.choice()` for each character selection

**Exclusion filters:**
- Ambiguous characters: `il1Lo0O`
- Non-obvious characters: `{}[]()/\\'"\`~,;:.<>`

---

## 5. Min-1-Per-Category Rule

When "Min 1 from each category" is enabled, the algorithm:

1. Takes **at least one character** from each selected set (Uppercase, Lowercase, Digits, Symbols)
2. Fills remaining length with random characters from the full pool
3. Shuffles the result to eliminate positional biases

---

## 6. Security Audit Guide

**To verify application security:**

1. **Source Code Review** — Check imports for `secrets` library
2. **Network Verification** — Ensure application has **Offline** status
3. **Build Verification** — Run via `python Secure_Pass_Pro.pyw` directly
4. **Integrity Checks** — Corrupted files trigger `err_integrity` warnings

---

## 7. Supported File Formats

| Extension | Purpose |
|-----------|---------|
| `.txt` | Plain text export |
| `.log` | Journal/archive |
| `.key` | Password storage format |
| `.pdf` | Secure document export |

**Integrity:** All saved files undergo SHA-256 hash verification on read.

---

## 8. Version History

**v3.9 (Current)**
- Corner radius customization (0-25px)
- Persistent settings (language, theme, sound, radius)
- 5‑star entropy visualization
- PDF export with UTF-8 (DejaVu Sans)
- SHA-256 integrity verification
- 60‑second clipboard auto-clear
- **Color-coded password field pulsation** (Red/Orange/Green)

---

## 9. Color Pulsation Animation ✨ NEW

The password field features a **0.3-second neon glow animation** after each generation, with colors indicating password strength:

| Strength | Entropy | Color | Visual Effect |
|----------|---------|-------|---------------|
| Weak | < 40 bits | 🔴 Red | Warning pulse |
| Medium | 40–79 bits | 🟠 Orange | Caution pulse |
| Strong | 80+ bits | 🟢 Green | Security pulse |

This provides **instant visual feedback** about password quality without needing to read the rating text.

**Technical implementation:** The animation changes the entry field's border color through 5 steps (60ms each) using `after()` calls, then restores the original border.

---

## 10. Settings & Customization

| Setting | Options | Persistence |
|---------|---------|-------------|
| Language | RU / EN / UA | ✅ Saved in `config.txt` |
| Theme | System / Light / Dark | ✅ Saved in `config.txt` |
| Sound | ON / OFF | ✅ Saved in `config.txt` |
| Corner Radius | 0-25 pixels | ✅ Saved in `config.txt` |

**Settings file location:** `%USERPROFILE%\.securepasspro\config.txt`

Settings are applied instantly without restart. Theme switching is safe and does not freeze the UI.

---

## 11. Sound Engine

| Aspect | Details |
|--------|---------|
| **Technology** | Windows Multimedia API (winmm) |
| **Sound file** | `Computer Mouse Click.mp3` (embedded in EXE) |
| **Sound type** | Mechanical mouse click (replaced standard Beep) |
| **Fallback** | Silent on non-Windows systems |
| **Toggle** | Via Settings panel (Sound ON/OFF) |

Sound provides satisfying tactile feedback for all UI actions: generate, copy, save, open, settings, etc.

---

## 12. Building from Source

### Prerequisites

```bash
pip install customtkinter qrcode[pil] pillow fpdf

PyInstaller Command (v3.9)

pyinstaller --noconfirm --onefile --windowed --clean --icon="icon.ico" --add-data "icon.ico;." --add-data "Computer Mouse Click.mp3;." --add-data "DejaVuSans.ttf;." --collect-all qrcode --collect-all customtkinter --hidden-import="PIL._tkinter_finder" --name "SecurePassPro" Secure_Pass_Pro.pyw

Running from Source

python Secure_Pass_Pro.pyw