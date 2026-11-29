<div align="center">

# 🔢 Primosophie

**Verwandle Wörter und Namen in Zahlen – und finde zu jeder Zahl die passenden Namen.**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-tkinter-informational)
![Abhängigkeiten](https://img.shields.io/badge/Abh%C3%A4ngigkeiten-keine-brightgreen)
![KI](https://img.shields.io/badge/KI-Claude%20%C2%B7%20OpenAI%20%C2%B7%20OpenRouter%20%C2%B7%20Ollama-8A2BE2)

[English](README.md) · **Deutsch** · [Français](README.fr.md) · [Español](README.es.md)

[Schnellstart](#-schnellstart) · [Funktionen](#-funktionen) · [KI-Suche](#-ki-namenssuche) · [Web-Version](#-web-version) · [Daten](#-daten--einstellungen) · [Hilfe](#-fehlersuche)

<img src="docs/screenshot-hell-fr.png" width="49%" alt="Primosophie im hellen Design"> <img src="docs/screenshot-dunkel-fr.png" width="49%" alt="Primosophie im dunklen Design">

</div>

---

## ✨ Funktionen

| | |
|---|---|
| 🧮 **Rechnen** | Wert, Primfaktoren, Quersumme und Wörter mit gleichem Wert |
| 🔎 **Nombre → mots** | Passende Wörter zu einer Zahl, auch mit Toleranz |
| 👶 **Namen finden** | Aus Listen oder per **KI** zu einer Zielsumme, optional mit Nachname |
| 📋 **Listen prüfen** | Viele Einträge auf einmal, auch aus einer Datei |
| ⭐ **Favoris** | Doppelklick markiert, dauerhaft gespeichert |
| 📤 **Export** | CSV (Excel) und TXT, Kopieren in die Zwischenablage |
| 🌙 **Komfort** | Dunkelmodus, Schriftgröße, wählbare Valeurs des lettres |
| 🔐 **Schlüssel** | API-Schlüssel optional im Schlüsselbund des Systems |
| 🌐 **Web** | Auch als einzelne HTML-Seite verfügbar |

## 🚀 Schnellstart

```bash
python3 primosophie.py
```

- **Python 3.8+** mit tkinter (Windows und macOS meist dabei, Linux: `sudo apt install python3-tk`)
- **Keine weiteren Pakete nötig.** Optional: `pip install keyring` für den sicheren Schlüsselspeicher.

## 🧮 So wird gerechnet

Jeder Buchstabe hat einen festen Wert: **A = 1**, danach die Primzahlen. Diese Methode funktioniert **nur auf Französisch**: Sie ist für französische Wörter und Namen gedacht.

| A | B | C | D | E | F | G | H | I | J | K | L | M |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 2 | 3 | 5 | 7 | 11 | 13 | 17 | 19 | 23 | 29 | 31 | 37 |

| N | O | P | Q | R | S | T | U | V | W | X | Y | Z |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 41 | 43 | 47 | 53 | 59 | 61 | 67 | 71 | 73 | 79 | 83 | 89 | 97 |

Der Wert eines Wortes ist die Summe seiner Buchstaben:

```
Anna = A(1) + N(41) + N(41) + A(1) = 84
Anna Maria = 84 + 117 = 201 = 3 × 67
```

Umlaute werden aufgelöst (ä → ae, ö → oe, ü → ue, ß → ss); das lässt sich abschalten (dann ä → a usw.). Über „Valeurs des lettres“ oben im Fenster gibt es zwei weitere Systeme: **A=1 … Z=26** und **Pythagoreisch (1–9)**. Beim Wechsel werden angezeigte Ergebnisse geleert, weil ihre Summen nicht mehr stimmen.

## 🗂 Die Tabs

| Tab | Was er kann |
|---|---|
| **Calculer un mot** | Buchstabenzerlegung, Summe, Primzahl?, Primfaktoren, Quersumme, Wörter mit gleichem Wert |
| **Nombre → mots** | Wörter aus der eingebauten oder einer eigenen Liste, die zu einer Zahl (± Toleranz) passen |
| **Suggérer des prénoms** | Zielsumme, Toleranz, Nachname, Anfangsbuchstabe, Geschlecht; Suche in Listen oder per KI |
| **Vérifier une liste** | Ein Eintrag pro Zeile (auch mit `;` oder `,`), optional mit Zielsumme und Abweichung |
| **Comparer** | Zwei Wörter: Differenz, größter gemeinsamer Teiler, gemeinsame Primfaktoren |
| **Favoris** | Alle mit ★ markierten Einträge |

**Eigene Listen** laden über „Charger une liste de mots …“ bzw. „Liste de prénoms perso …“: Textdatei, ein Eintrag pro Zeile (Text nach `;` oder Tabulator wird ignoriert).

### Ergebnistabellen

Überall gleich: **Spaltenkopf anklicken** zum Sortieren, **Filter** über dem Ergebnis, **Doppelklick** setzt einen Favoris, **Kopieren** und **Exportieren …** (CSV mit Semikolon für Excel, oder TXT).

## 🤖 KI-Namenssuche

Die KI **erfindet nur Kandidaten**, gerechnet wird ausschließlich vom Programm. Nach jeder Runde bekommt die KI die echten Summen zurück und kann gezielt nachbessern.

```mermaid
flowchart LR
    A[Wunsch und Zielsumme] --> B[KI schlägt Namen vor]
    B --> C[Programm berechnet die Summen]
    C --> D{Treffer?}
    D -- ja --> E[Anzeige in der Tabelle]
    D -- Rückmeldung mit echten Summen --> B
```

**So geht's:** Tab „Suggérer des prénoms“ → Zielsumme einstellen → **Wunsch** eintragen (z. B. „französische Mädchennamen mit der Bedeutung Stärke“) → Anbieter und Modell wählen → **Chercher avec l’IA**.

### Anbieter

| Anbieter | Kosten | Schlüssel (Umgebungsvariable) |
|---|---|---|
| **Claude** (Anthropic) | kostenpflichtig | `ANTHROPIC_API_KEY` |
| **OpenAI** | kostenpflichtig | `OPENAI_API_KEY` |
| **OpenRouter (free)** | kostenlos (`:free`-Modelle, mit Limits) | `OPENROUTER_API_KEY` |
| **Ollama (local)** | kostenlos, läuft auf dem eigenen Rechner | keiner nötig |

<details>
<summary><b>🆓 Kostenlos starten: OpenRouter</b></summary>

1. Kostenlosen Account auf [openrouter.ai](https://openrouter.ai) anlegen und einen API-Schlüssel erzeugen.
2. Im Programm den Anbieter **OpenRouter (free)** wählen und den Schlüssel eintragen.
3. **Charger les modèles** klicken – es erscheinen nur Modelle mit der Endung `:free`.
4. Ein Modell wählen und suchen.

Die Auswahl freier Modelle ändert sich oft; das voreingestellte Beispielmodell kann fehlen. Nach „Charger les modèles“ stehen außerdem Ersatzmodelle für den automatischen Wechsel bereit.
</details>

<details>
<summary><b>💻 Komplett lokal: Ollama</b></summary>

1. Ollama installieren und starten.
2. Ein Modell holen, z. B. `ollama pull llama3.1`.
3. Im Programm **Ollama (local)** wählen, das Schlüsselfeld bleibt leer.

Alles bleibt auf dem eigenen Rechner, es entstehen keine Kosten.
</details>

### Praktisch beim Suchen

| | |
|---|---|
| ⏹ **Abbrechen** | Beendet sofort; Treffer der fertigen Runden bleiben stehen |
| 📶 **Fortschritt** | Balken pro Runde, dazu ein Hinweis auf die maximale Zahl der Anfragen |
| 🔁 **Modellwechsel** | Bei Limit, Ausfall, Zeitüberschreitung oder unbrauchbarer Antwort probiert das Programm automatisch weitere Modelle (OpenRouter/Ollama). Bei falschem Schlüssel wechselt es nicht. |
| 🧠 **Cache** | Frühere Vorschläge zum selben Wunsch werden bei neuer Zielsumme sofort geprüft, ohne Anfrage |
| ✍️ **Complément** | Freitext für die KI, z. B. „nur seltene Namen“ |
| 🕘 **Verlauf** | Die letzten 50 Suchen, übernehmen oder erneut starten |

> [!TIP]
> Kleine freie Modelle halten sich manchmal schlecht an das geforderte Antwortformat. Dann hilft ein anderes Modell oder mehr Runden.

## 🌐 Web-Version

Neben dem Desktop-Programm gibt es zwei Web-Versionen als einzelne Datei. Sie laufen in jedem Browser, installiert werden muss nichts.

| Funktion | Desktop `primosophie.py` | Web `primosophie.html` | Web + KI `primosophie-ki.html` |
|---|:-:|:-:|:-:|
| Rechnen, Nombre → mots, Namen aus Listen, Listen prüfen, Comparer | ✅ | ✅ | ✅ |
| Favoris, Dunkelmodus, Buchstabensysteme | ✅ | ✅ | ✅ |
| KI-Namenssuche mit Abbruch und Modellwechsel | ✅ | ❌ | ✅ |
| Cache und Verlauf | ✅ | ❌ | ❌ |
| CSV/TXT-Export | ✅ | ❌ (nur Kopieren) | ❌ (nur Kopieren) |
| Schlüssel im Schlüsselbund des Systems | ✅ | – | ❌ (Browser-Speicher, optional) |

> [!NOTE]
> **Web + KI:** `primosophie-ki.html` lokal per Doppelklick öffnen. Eine gehostete Kopie kann keine KI-Server ansprechen, weil der Browser das blockiert. Bei **Ollama** den Dienst mit `OLLAMA_ORIGINS=*` starten, sonst blockiert der Browser die Anfrage. Ein gespeicherter API-Schlüssel liegt unverschlüsselt im Browser-Speicher und nur, wenn du das Häkchen setzt.

## 💾 Daten & Einstellungen

Desktop-Programm: Alles liegt im Benutzerordner (`~`) und ist nur für den Benutzer lesbar.

| Datei | Inhalt |
|---|---|
| `.primosophie.json` | Anbieter, Modelle, Design, Schriftgröße, Valeurs des lettres, Optionen |
| `.primosophie_favoriten.json` | Favoris |
| `.primosophie_verlauf.json` | Suchverlauf |
| `.primosophie_cache.json` | frühere KI-Vorschläge je Wunsch |

**API-Schlüssel speichern:** Mit dem Häkchen landet der Schlüssel im **Schlüsselbund des Systems**, wenn `keyring` installiert und ein Schlüsselbund vorhanden ist. Sonst steht er in `.primosophie.json`. Schlüssel aus Umgebungsvariablen werden nie abgelegt, und beim Entfernen des Häkchens wird der gespeicherte Schlüssel gelöscht.

> [!WARNING]
> Ohne Schlüsselbund wird der Schlüssel **unverschlüsselt** in der Datei gespeichert. Die Beschriftung am Häkchen zeigt, was gerade gilt.

> [!NOTE]
> **Datenschutz:** Bei der KI-Suche gehen Wunsch, Zielsumme, Toleranz, Complément, ein ggf. eingegebener **Nachname** und die bisher versuchten Namen samt Summen an den gewählten Anbieter. Mit Ollama bleibt alles lokal; ohne KI-Suche wird nichts gesendet.

## 🩺 Fehlersuche

<details>
<summary><b>„« Pas de connexion à l’API »“</b></summary>

Internetverbindung prüfen. Bei Ollama muss der Dienst laufen.
</details>

<details>
<summary><b>Fehler 401 oder 403</b></summary>

Der Schlüssel ist falsch oder hat keine Berechtigung für das Modell.
</details>

<details>
<summary><b>Fehler 429 (Limit erreicht)</b></summary>

Bei `:free`-Modellen häufig. „Bei Fehlern anderes Modell versuchen“ aktivieren (und vorher „Charger les modèles“ klicken) oder später erneut versuchen.
</details>

<details>
<summary><b>Keine Treffer</b></summary>

Mehr Runden, etwas Toleranz oder einen weiter gefassten Wunsch versuchen. Ein zusätzlicher Hinweis im Feld „Complément“ kann ebenfalls helfen.
</details>

<details>
<summary><b>Symbole (★, ▲▼) erscheinen als Kästchen</b></summary>

Der Systemschrift fehlt das Zeichen. Das betrifft nur die Anzeige, nicht die Funktion.
</details>

## 📁 Dateien

```
primosophie.py         das komplette Desktop-Programm
primosophie.html       Web-Version (ohne KI-Suche)
primosophie-ki.html    Web-Version mit KI-Suche (lokal öffnen)
README.md              English
README.de.md           diese Anleitung (Deutsch)
README.fr.md           Français
README.es.md           Español
docs/                  Screenshots für die README
```

---

<div align="center">

© 2026 Noel Joan

</div>
