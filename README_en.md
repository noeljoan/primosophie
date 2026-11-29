<div align="center">

# 🔢 Primosophie

**Turn words and names into numbers – and find the names that fit any number.**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-tkinter-informational)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![AI](https://img.shields.io/badge/AI-Claude%20%C2%B7%20OpenAI%20%C2%B7%20OpenRouter%20%C2%B7%20Ollama-8A2BE2)

**English** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md)

[Quick start](#-quick-start) · [Features](#-features) · [AI search](#-ai-name-search) · [Web version](#-web-version) · [Data](#-data--settings) · [Help](#-troubleshooting)

<img src="docs/screenshot-hell-fr.png" width="49%" alt="Primosophie, light theme"> <img src="docs/screenshot-dunkel-fr.png" width="49%" alt="Primosophie, dark theme">

</div>

---

## ✨ Features

| | |
|---|---|
| 🧮 **Calculate** | Value, prime factors, digit sum and words with the same value |
| 🔎 **Number → words** | Words that match a number, optionally with a tolerance |
| 👶 **Find names** | From lists or with **AI** for a target sum, optionally with a surname |
| 📋 **Check lists** | Many entries at once, also from a file |
| ⭐ **Favorites** | Double-click to mark, saved permanently |
| 📤 **Export** | CSV (Excel) and TXT, copy to clipboard |
| 🌙 **Comfort** | Dark mode, font size, selectable letter values |
| 🔐 **Keys** | API key optionally stored in the system keychain |
| 🇫🇷 **French expressions** | Designed for French words and names; the interface is in French |
| 🌐 **Web** | Also available as a single HTML page |

## 🇫🇷 French only

> [!IMPORTANT]
> Primosophie works **only with French expressions**: the words and names you enter and the suggestions of the AI are meant to be French, and the **interface of the app is in French**. This README exists in English, Deutsch and Español as a guide only. The names of buttons and tabs below are therefore given in French.

## 🚀 Quick start

```bash
python3 primosophie.py
```

- **Python 3.8+** with tkinter (usually included on Windows and macOS; Linux: `sudo apt install python3-tk`)
- **No further packages needed.** Optional: `pip install keyring` for secure key storage.

## 🧮 How it is calculated

Every letter has a fixed value: **A = 1**, then the prime numbers.

| A | B | C | D | E | F | G | H | I | J | K | L | M |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 2 | 3 | 5 | 7 | 11 | 13 | 17 | 19 | 23 | 29 | 31 | 37 |

| N | O | P | Q | R | S | T | U | V | W | X | Y | Z |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 41 | 43 | 47 | 53 | 59 | 61 | 67 | 71 | 73 | 79 | 83 | 89 | 97 |

The value of a word is the sum of its letters:

```
Anna = A(1) + N(41) + N(41) + A(1) = 84
Anna Maria = 84 + 117 = 201 = 3 × 67
```

Umlauts are resolved (ä → ae, ö → oe, ü → ue, ß → ss); this can be switched off (then ä → a etc.). Two more systems are available under "Valeurs des lettres" at the top of the window: **A=1 … Z=26** and **Pythagorean (1–9)**. Switching clears the displayed results because their sums no longer match.

## 🗂 The tabs

| Tab | What it does |
|---|---|
| **Calculer un mot** | Letter breakdown, sum, prime?, prime factors, digit sum, words with the same value |
| **Nombre → mots** | Words from the built-in or your own list that match a number (± tolerance) |
| **Suggérer des prénoms** | Target sum, tolerance, surname, first letter, gender; search in lists or with AI |
| **Vérifier une liste** | One entry per line (also separated by `;` or `,`), optionally with target sum and deviation |
| **Comparer** | Two words: difference, greatest common divisor, shared prime factors |
| **Favoris** | All entries marked with ★ |

**Your own lists:** load them via "Charger une liste de mots …" or "Liste de prénoms perso …": a text file with one entry per line (text after a `;` or tab is ignored).

### Result tables

Same everywhere: **click a column header** to sort, **filter** above the results, **double-click** to set a favorite, **copy** and **export** (CSV with semicolon for Excel, or TXT).

## 🤖 AI name search

The AI **only proposes candidates**; the program does all the math. After every round the AI gets the real sums back and can improve its guesses.

```mermaid
flowchart LR
    A[Wish and target sum] --> B[AI proposes names]
    B --> C[Program calculates the sums]
    C --> D{Hits?}
    D -- yes --> E[Shown in the table]
    D -- feedback with real sums --> B
```

**How to:** tab "Suggérer des prénoms" → set the target sum → enter a **wish** (e.g. "French girl names meaning strength") → choose provider and model → **Chercher avec l’IA**.

### Providers

| Provider | Cost | Key (environment variable) |
|---|---|---|
| **Claude** (Anthropic) | paid | `ANTHROPIC_API_KEY` |
| **OpenAI** | paid | `OPENAI_API_KEY` |
| **OpenRouter (free)** | free (`:free` models, rate-limited) | `OPENROUTER_API_KEY` |
| **Ollama (local)** | free, runs on your own computer | none needed |

<details>
<summary><b>🆓 Start for free: OpenRouter</b></summary>

1. Create a free account at [openrouter.ai](https://openrouter.ai) and generate an API key.
2. In the app, choose the provider **OpenRouter (free)** and enter the key.
3. Click **Charger les modèles** – only models ending in `:free` are listed.
4. Pick a model and search.

The selection of free models changes often; the preset example model may be gone. After loading the list, replacement models for the automatic switch are available too.
</details>

<details>
<summary><b>💻 Fully local: Ollama</b></summary>

1. Install and start Ollama.
2. Pull a model, e.g. `ollama pull llama3.1`.
3. In the app choose **Ollama (local)**; leave the key field empty.

Everything stays on your computer and costs nothing.
</details>

### Handy while searching

| | |
|---|---|
| ⏹ **Cancel** | Stops immediately; hits from finished rounds stay |
| 📶 **Progress** | Bar per round, plus a note on the maximum number of requests |
| 🔁 **Model switch** | On rate limit, outage, timeout or unusable answer the program automatically tries further models (OpenRouter/Ollama). It does not switch on a wrong key. |
| 🧠 **Cache** | Earlier suggestions for the same wish are checked instantly against a new target sum, without a request |
| ✍️ **Extra** | Free text for the AI, e.g. "only rare names" |
| 🕘 **History** | The last 50 searches; reuse or restart them |

> [!TIP]
> Small free models sometimes follow the requested answer format poorly. Try another model or more rounds.

## 🌐 Web version

Besides the desktop app there are two single-file web versions. Open them in any browser; nothing needs to be installed.

| Feature | Desktop `primosophie.py` | Web `primosophie.html` | Web + AI `primosophie-ki.html` |
|---|:-:|:-:|:-:|
| Calculate, number → words, names from lists, check lists, compare | ✅ | ✅ | ✅ |
| Favorites, dark mode, letter systems | ✅ | ✅ | ✅ |
| AI name search with cancel and model switch | ✅ | ❌ | ✅ |
| Cache and history | ✅ | ❌ | ❌ |
| CSV/TXT export | ✅ | ❌ (copy only) | ❌ (copy only) |
| Key in the system keychain | ✅ | – | ❌ (browser storage, opt-in) |

> [!NOTE]
> **Web + AI:** open `primosophie-ki.html` locally by double-click. A hosted copy cannot call AI servers because the browser blocks it. For **Ollama**, start the service with `OLLAMA_ORIGINS=*`, otherwise the browser blocks the request. A saved API key lives unencrypted in the browser storage and only if you tick the box.

## 💾 Data & settings

Desktop app: everything lives in your home folder (`~`) and is readable by your user only.

| File | Content |
|---|---|
| `.primosophie.json` | Provider, models, theme, font size, letter values, options |
| `.primosophie_favoriten.json` | Favorites |
| `.primosophie_verlauf.json` | Search history |
| `.primosophie_cache.json` | Earlier AI suggestions per wish |

**Storing the API key:** with the checkbox ticked, the key goes into the **system keychain** if `keyring` is installed and a keychain is available. Otherwise it is written to `.primosophie.json`. Keys from environment variables are never stored, and unticking the box deletes the stored key.

> [!WARNING]
> Without a keychain the key is stored **unencrypted** in the file. The label next to the checkbox shows which applies.

> [!NOTE]
> **Privacy:** during an AI search, the wish, target sum, tolerance, extra text, an optionally entered **surname** and the names tried so far with their sums are sent to the chosen provider. With Ollama everything stays local; without AI search nothing is sent.

## 🩺 Troubleshooting

<details>
<summary><b>« Pas de connexion à l’API »</b></summary>

Check your internet connection. With Ollama the service must be running.
</details>

<details>
<summary><b>Error 401 or 403</b></summary>

The key is wrong or has no permission for the model.
</details>

<details>
<summary><b>Error 429 (rate limit reached)</b></summary>

Common with `:free` models. Enable switching to another model on errors (and click "Charger les modèles" first) or try again later.
</details>

<details>
<summary><b>No hits</b></summary>

Try more rounds, a little tolerance or a broader wish. An extra hint in the "Complément" field can also help.
</details>

<details>
<summary><b>Symbols (★, ▲▼) appear as boxes</b></summary>

Your system font lacks the character. This only affects the display, not the function.
</details>

## 📁 Files

```
primosophie.py         the complete desktop app
primosophie.html       web version (no AI search)
primosophie-ki.html    web version with AI search (open locally)
README.md              this guide (English)
README.de.md           Deutsch
README.fr.md           Français
README.es.md           Español
docs/                  screenshots for the README
```

---

<div align="center">

© 2026 Noel Joan

</div>
