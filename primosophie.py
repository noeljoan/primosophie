#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Noel Joan
"""
Primosophie – GUI-Anwendung (Tkinter, nur Standardbibliothek)

Jeder Buchstabe erhält einen Primzahlwert (A=1, B=2, C=3, D=5, E=7, F=11 ...,
Z=97). Die Summe der Buchstabenwerte ist der Wert eines Wortes.

Funktionen
  * Wort / Name berechnen (Summe, Primfaktoren, Quersumme)
  * Zahl -> Wörter: findet Wörter mit gleichem Wert (z. B. 999)
  * Namen vorschlagen: passende Vornamen zu einer Zielsumme
  * Zwei Wörter vergleichen (gleiche Summe, gemeinsame Primfaktoren)
  * Eigene Wort- und Namenslisten (eine Zeile pro Eintrag) ladbar
  * KI-Namenssuche (Claude, OpenAI, OpenRouter free, Ollama) mit Abbruch,
    Fortschrittsanzeige, Modellwechsel bei Fehlern, Cache und Verlauf
  * Ergebnisse sortieren, filtern, exportieren (CSV/TXT), kopieren, Favoriten
  * Liste mehrerer Einträge auf einmal prüfen
  * Wählbare Buchstabenwerte, Dunkelmodus, Schriftgröße
  * API-Schlüssel optional speichern (Schlüsselbund, sonst Datei)

Start:  python primosophie.py
"""

import csv
import json
import os
import queue
import re
import socket
import threading
import time
import unicodedata
import urllib.error
import urllib.request
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import font as tkfont
from math import gcd

# --------------------------------------------------------------------------
# Buchstabenwerte: A=1, danach die Primzahlen 2, 3, 5, 7 ...
# --------------------------------------------------------------------------
BUCHSTABEN = "abcdefghijklmnopqrstuvwxyz"
WERTE = [1, 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37,
         41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
TABELLE = dict(zip(BUCHSTABEN, WERTE))

# Wählbare Buchstabenwerte. TABELLE wird beim Wechsel in-place ersetzt.
SYSTEME = {
    "Primosophie (A=1, dann Primzahlen)": WERTE,
    "Einfach (A=1 … Z=26)": list(range(1, 27)),
    "Pythagoreisch (1–9, wiederholt)": [(i % 9) + 1 for i in range(26)],
}
SYSTEM_STANDARD = next(iter(SYSTEME))
_system = SYSTEM_STANDARD


def setze_system(name):
    """Buchstabenwerte umstellen; unbekannte Namen ergeben das Standardsystem."""
    global _system
    if name not in SYSTEME:
        name = SYSTEM_STANDARD
    TABELLE.clear()
    TABELLE.update(zip(BUCHSTABEN, SYSTEME[name]))
    _system = name

# --------------------------------------------------------------------------
# Eingebaute Listen (klein, erweiterbar über Dateien)
# --------------------------------------------------------------------------
WOERTER = """Liebe Weisheit Gott Licht Wahrheit Frieden Hoffnung Glaube Freiheit
Gerechtigkeit Schönheit Wissen Leben Tod Seele Geist Herz Himmel Erde Wasser
Feuer Luft Sonne Mond Stern Zeit Raum Wahnsinn Zufall Schicksal Gnade Mut
Stärke Vernunft Gewissen Freude Trauer Angst Hass Neid Stolz Demut Glück Segen
Wunder Traum Wille Kraft Natur Mensch Kind Mutter Vater Bruder Schwester
Freund Feind Teufel Engel Paradies Hölle Himmelreich Ewigkeit Unendlichkeit
amour sagesse dieu bien mal lucifer lumière vérité paix espoir foi liberté
justice beauté savoir vie mort âme esprit coeur ciel terre eau feu air soleil
lune étoile temps espace hasard destin grâce courage force raison conscience
joie tristesse peur haine orgueil bonheur miracle rêve volonté nature homme
enfant mère père frère soeur ami ennemi diable ange paradis enfer éternité
love wisdom god light truth peace hope faith freedom justice beauty knowledge
life death soul spirit heart heaven earth water fire air sun moon star time
space chance fate grace courage strength reason conscience joy sorrow fear
hate pride happiness miracle dream will nature man child mother father
brother sister friend enemy devil angel paradise hell eternity infinity""".split()

NAMEN_W = """Anna Emma Mia Hannah Sophia Emilia Lena Lea Marie Johanna Clara Laura
Lisa Julia Sarah Katharina Charlotte Mathilda Luisa Amelie Paula Greta Helena
Isabella Elisa Nora Alina Mara Selina Valentina Victoria Alexandra Carolin
Franziska Magdalena Theresa Barbara Elisabeth Ingrid Monika Sabine Petra Claudia
Christina Eva Ida Ella Frieda Leonie Marlene Mila Nele Pia Ronja Sina Tamara
Vera Xenia Yvonne Zoe Bianca Celina Diana Elena Fiona Gabriele Henrike Irina
Jasmin Karolina Lilly Melanie Nadine Olivia Rebecca Stefanie Tanja Ulrike
Verena Wilma Josephine Annika Britta Dorothea Eleonora Felicitas Giulia
Isabelle Juliane Kristina Lucia Natalie Patricia Romy Sandra Svenja
Marie Sophie Camille Chloé Léa Manon Inès Juliette Louise Alice Margaux
Carmen Rosa Lucía Sofía Valeria Camila Isabel Gabriela Daniela""".split()

NAMEN_M = """Noah Ben Leon Paul Finn Elias Jonas Luis Felix Maximilian Lukas Henry
Theo Anton Emil Oskar Moritz Julian David Alexander Daniel Tobias Michael
Thomas Stefan Andreas Markus Christian Martin Peter Jürgen Klaus Wolfgang
Matthias Sebastian Florian Johannes Jakob Niklas Philipp Samuel Simon Tim
Eliot Adrian Benedikt Carlos Dominik Eric Fabian Georg Hannes Ivan Jan Kilian
Lennart Marco Nico Otto Raphael Silas Tom Urs Viktor Walter Xaver Yannick
Zacharias Armin Bruno Cedric Dennis Erik Friedrich Gregor Hugo Ingo Joachim
Konrad Ludwig Manuel Norbert Patrick Rainer Sven Timo Uwe Vincent Willi
Noel Joan Pierre Jean Louis Antoine Mateo Diego Santiago Alejandro
Lucas Hugo Gabriel Arthur Jules Nathan Raphaël Étienne Mathieu Georges
Mateo Javier Carlos Miguel Pablo Sergio Fernando Rafael Andrés""".split()

# --------------------------------------------------------------------------
# Berechnung
# --------------------------------------------------------------------------

def normalisieren(text, umlaut_ae=True):
    """Auf Buchstaben a-z reduzieren. Umlaute: ä->ae (oder ä->a), ß->ss."""
    t = text.lower()
    if umlaut_ae:
        for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue")):
            t = t.replace(a, b)
    t = t.replace("ß", "ss").replace("œ", "oe").replace("æ", "ae")
    t = unicodedata.normalize("NFKD", t)
    return "".join(c for c in t if "a" <= c <= "z")


def wert(text, umlaut_ae=True):
    return sum(TABELLE[c] for c in normalisieren(text, umlaut_ae))


def zerlegung(text, umlaut_ae=True):
    """Liste (Buchstabe, Wert) der normalisierten Buchstaben."""
    return [(c.upper(), TABELLE[c]) for c in normalisieren(text, umlaut_ae)]


def quersumme(n):
    return sum(int(d) for d in str(abs(n)))


def faktorisieren(n):
    """Primfaktoren als Liste [(p, exponent), ...]; leer für n < 2."""
    erg, p = [], 2
    while n >= 2 and p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            erg.append((p, e))
        p += 1 if p == 2 else 2
    if n >= 2:
        erg.append((n, 1))
    return erg


def faktoren_text(n):
    f = faktorisieren(n)
    if not f:
        return "–"
    return " × ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in f)


def ist_prim(n):
    f = faktorisieren(n)
    return len(f) == 1 and f[0][1] == 1


def finde(eintraege, ziel, toleranz=0, umlaut_ae=True, anfang="",
          nachname="", nur_vorname=True, limit=1000):
    """Einträge, deren Wert (ggf. mit Nachname) um höchstens `toleranz` von
    `ziel` abweicht. Ergebnis: [(Eintrag, Summe, Abweichung)]."""
    anf = normalisieren(anfang, umlaut_ae)[:1]
    erg = []
    for e in sorted(set(eintraege), key=lambda s: s.lower()):
        if anf and not normalisieren(e, umlaut_ae).startswith(anf):
            continue
        text = e if nur_vorname else f"{e} {nachname}"
        s = wert(text, umlaut_ae)
        if s == 0:
            continue
        if abs(s - ziel) <= toleranz:
            erg.append((e, s, s - ziel))
    erg.sort(key=lambda t: (abs(t[2]), t[0].lower()))
    return erg[:limit]


def lade_liste(pfad):
    with open(pfad, encoding="utf-8") as fh:
        zeilen = [re.split(r"[;\t]", z)[0].strip() for z in fh]
    return [z for z in zeilen if z]


# --------------------------------------------------------------------------
# KI-Vorschläge (Claude-API). Die KI erfindet Kandidaten, die Summen
# berechnet ausschließlich das Programm: Sprachmodelle rechnen unzuverlässig.
# --------------------------------------------------------------------------
KI_MODELL = "claude-sonnet-5-5"
KI_URL = "https://api.anthropic.com/v1/messages"
KI_SYSTEM = ("Du hilfst bei der Namenssuche für eine Primosophie-Anwendung. "
             "Antworte ausschließlich mit einem gültigen JSON-Array, ohne Text "
             "davor oder danach.")


ANBIETER = ["Claude (Anthropic)", "OpenAI", "OpenRouter (free)", "Ollama (lokal)"]
ANBIETER_ENV = {"Claude (Anthropic)": "ANTHROPIC_API_KEY", "OpenAI": "OPENAI_API_KEY",
                "OpenRouter (free)": "OPENROUTER_API_KEY", "Ollama (lokal)": "OLLAMA_API_KEY"}
# OpenAI-kompatible Anbieter (Chat-Completions-API): Basis-URL
CHAT_BASIS = {"OpenRouter (free)": "https://openrouter.ai/api/v1",
              "Ollama (lokal)": "http://localhost:11434/v1"}
# Anbieter, die ohne API-Schlüssel funktionieren
OHNE_SCHLUESSEL = {"Ollama (lokal)"}
# Vorschläge für die Modellauswahl. Das Feld ist frei editierbar, und der
# Button „Modelle laden“ holt die für den Schlüssel gültigen IDs vom Anbieter.
STANDARD_MODELLE = {
    "Claude (Anthropic)": ["claude-sonnet-5-5", "claude-opus-5-5", "claude-haiku-5-5"],
    "OpenAI": ["gpt-6.2-astra", "gpt-6.2-sol", "gpt-6-luna"],
    # Beispiele: die Liste der freien Modelle ändert sich oft, daher
    # „Modelle laden“ klicken (zeigt bei OpenRouter nur die ":free"-Modelle).
    "OpenRouter (free)": ["meta-llama/llama-3.3-70b-instruct:free"],
    "Ollama (lokal)": ["llama3.1"],
}
OPENAI_URL = "https://api.openai.com/v1"


# Gespeicherte Daten (alle optional, im Benutzerordner, nur für den Benutzer lesbar)
_HOME = os.path.expanduser("~")
EINSTELLUNGEN = os.path.join(_HOME, ".primosophie.json")
FAVORITEN_PFAD = os.path.join(_HOME, ".primosophie_favoriten.json")
VERLAUF_PFAD = os.path.join(_HOME, ".primosophie_verlauf.json")
CACHE_PFAD = os.path.join(_HOME, ".primosophie_cache.json")
TRESOR_DIENST = "primosophie"


def _json_laden(pfad, standard):
    try:
        with open(pfad, encoding="utf-8") as fh:
            daten = json.load(fh)
        return daten if isinstance(daten, type(standard)) else standard
    except (OSError, ValueError):
        return standard


def _json_speichern(pfad, daten):
    """Atomar schreiben, chmod 600. True bei Erfolg."""
    tmp = pfad + ".tmp"
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(daten, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, pfad)
        return True
    except OSError:
        return False


def einstellungen_laden():
    return _json_laden(EINSTELLUNGEN, {})


def einstellungen_speichern(daten):
    return _json_speichern(EINSTELLUNGEN, daten)


def favoriten_laden():
    """{Name: Bedeutung}"""
    liste = _json_laden(FAVORITEN_PFAD, [])
    return {str(d["name"]): str(d.get("info", "")) for d in liste
            if isinstance(d, dict) and d.get("name")}


def favoriten_speichern(favoriten):
    return _json_speichern(FAVORITEN_PFAD, [{"name": n, "info": i}
                                            for n, i in favoriten.items()])


def verlauf_laden():
    return [d for d in _json_laden(VERLAUF_PFAD, []) if isinstance(d, dict)]


def verlauf_speichern(verlauf):
    return _json_speichern(VERLAUF_PFAD, verlauf[-50:])


def wunsch_schluessel(wunsch):
    return " ".join(wunsch.lower().split())


def cache_laden():
    """{Wunsch: {Name: Bedeutung}} – frühere KI-Vorschläge je Wunsch."""
    daten = _json_laden(CACHE_PFAD, {})
    return {k: v for k, v in daten.items() if isinstance(v, dict)}


def cache_speichern(cache, max_wuensche=30, max_namen=3000):
    while len(cache) > max_wuensche:
        cache.pop(next(iter(cache)))
    kurz = {k: dict(list(v.items())[-max_namen:]) for k, v in cache.items()}
    return _json_speichern(CACHE_PFAD, kurz)


# Optionaler Schlüsselbund des Betriebssystems (Bibliothek „keyring“).
_tresor_ok = None


def tresor_verfuegbar():
    global _tresor_ok
    if _tresor_ok is None:
        try:
            import keyring
            keyring.get_password(TRESOR_DIENST, "__test__")
            _tresor_ok = True
        except Exception:
            _tresor_ok = False
    return _tresor_ok


def schluessel_laden(cfg):
    """Schlüssel aus der Datei (ältere Versionen/Ausweichlösung) und dem Schlüsselbund."""
    erg = dict(cfg.get("keys", {})) if isinstance(cfg.get("keys"), dict) else {}
    if tresor_verfuegbar():
        import keyring
        for a in ANBIETER:
            try:
                wert_ = keyring.get_password(TRESOR_DIENST, a)
            except Exception:
                wert_ = None
            if wert_:
                erg[a] = wert_
    return erg


def schluessel_ablegen(keys, vorher=None):
    """Schlüssel speichern bzw. (bei leerem Eintrag) löschen.
    vorher: Anbieter, deren Schlüssel schon im Schlüsselbund liegen; nur für
    diese wird beim Löschen der Schlüsselbund angefasst (None = alle).
    Ergebnis: (Ort, Schlüssel für die Einstellungsdatei); Ort ist
    „Schlüsselbund“ oder „Datei“."""
    if tresor_verfuegbar():
        import keyring
        try:
            for a in ANBIETER:
                if keys.get(a):
                    keyring.set_password(TRESOR_DIENST, a, keys[a])
                elif vorher is None or a in vorher:
                    try:
                        keyring.delete_password(TRESOR_DIENST, a)
                    except Exception:
                        pass
            return "Schlüsselbund", {}
        except Exception:
            pass
    return "Datei", dict(keys)


class ApiFehler(RuntimeError):
    def __init__(self, msg, code=None):
        super().__init__(msg)
        self.code = code


def _http_json(url, body, headers, timeout):
    """JSON per POST (body gegeben) oder GET; Fehler als ApiFehler."""
    daten = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=daten, headers=headers,
                                 method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode("utf-8")).get("error", {})
            msg = err.get("message", "") if isinstance(err, dict) else str(err)
        except Exception:
            msg = ""
        raise ApiFehler(f"API-Fehler {e.code}: {msg or e.reason}", e.code)
    except urllib.error.URLError as e:
        if isinstance(e.reason, (TimeoutError, socket.timeout)):
            raise ApiFehler("Zeitüberschreitung bei der Verbindung zur API", 408)
        raise ApiFehler(f"Keine Verbindung zur API: {e.reason}")
    except (TimeoutError, socket.timeout):
        raise ApiFehler("Zeitüberschreitung: die API hat nicht rechtzeitig geantwortet", 408)
    except (OSError, ValueError) as e:
        raise ApiFehler(f"Netzwerk- oder Antwortfehler: {e}")


def claude_anfrage(prompt, api_key, modell=KI_MODELL, system=KI_SYSTEM,
                   timeout=120):
    """Eine Anfrage an die Claude-API (nur Standardbibliothek)."""
    body = {"model": modell, "max_tokens": 4000,
            "messages": [{"role": "user", "content": prompt}]}
    if system:
        body["system"] = system
    antwort = _http_json(KI_URL, body, {
        "content-type": "application/json", "x-api-key": api_key,
        "anthropic-version": "2023-06-01"}, timeout)
    return "".join(b.get("text", "") for b in antwort.get("content", [])
                   if b.get("type") == "text")


def openai_anfrage(prompt, api_key, modell, system=KI_SYSTEM, timeout=180):
    """OpenAI: zuerst die Responses-API, bei 404 die Chat-Completions-API."""
    kopf = {"content-type": "application/json",
            "Authorization": f"Bearer {api_key}"}
    try:
        antwort = _http_json(f"{OPENAI_URL}/responses",
                             {"model": modell, "instructions": system,
                              "input": prompt}, kopf, timeout)
        teile = []
        for item in antwort.get("output", []):
            for c in item.get("content") or []:
                if c.get("type") == "output_text":
                    teile.append(c.get("text", ""))
        return "".join(teile)
    except ApiFehler as e:
        if e.code != 404:
            raise
    antwort = _http_json(f"{OPENAI_URL}/chat/completions",
                         {"model": modell, "messages": [
                             {"role": "system", "content": system},
                             {"role": "user", "content": prompt}]}, kopf, timeout)
    return antwort["choices"][0]["message"].get("content") or ""


def chat_anfrage(basis, prompt, api_key, modell, system=KI_SYSTEM, timeout=180):
    """OpenAI-kompatible Chat-Completions-API (OpenRouter, Ollama, ...)."""
    kopf = {"content-type": "application/json"}
    if api_key:
        kopf["Authorization"] = f"Bearer {api_key}"
    antwort = _http_json(f"{basis}/chat/completions",
                         {"model": modell, "messages": [
                             {"role": "system", "content": system},
                             {"role": "user", "content": prompt}]}, kopf, timeout)
    if not antwort.get("choices"):
        err = antwort.get("error")
        if isinstance(err, dict):
            code = err.get("code")
            raise ApiFehler(f"API-Fehler: {err.get('message') or err}",
                            code if isinstance(code, int) else None)
        raise ApiFehler("Die API lieferte keine Antwort (leere Auswahl)")
    return antwort["choices"][0]["message"].get("content") or ""


def ki_anfrage(prompt, anbieter, api_key, modell):
    if anbieter in CHAT_BASIS:
        return chat_anfrage(CHAT_BASIS[anbieter], prompt, api_key, modell)
    if anbieter == "OpenAI":
        return openai_anfrage(prompt, api_key, modell)
    return claude_anfrage(prompt, api_key, modell=modell)


def modelle_laden(anbieter, api_key, timeout=20):
    """Modell-IDs, die der Schlüssel beim Anbieter nutzen darf."""
    if anbieter in CHAT_BASIS:
        kopf = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        antwort = _http_json(f"{CHAT_BASIS[anbieter]}/models", None, kopf, timeout)
        ids = [m["id"] for m in antwort.get("data", []) if "id" in m]
        if anbieter == "OpenRouter (free)":
            ids = [i for i in ids if i.endswith(":free")]
        return sorted(ids)
    if anbieter == "OpenAI":
        antwort = _http_json(f"{OPENAI_URL}/models", None,
                             {"Authorization": f"Bearer {api_key}"}, timeout)
        unpassend = ("embedding", "whisper", "tts", "dall-e", "image", "moderation",
                     "audio", "realtime", "transcribe", "search", "babbage", "davinci")
        ids = [m["id"] for m in antwort.get("data", []) if "id" in m]
        ids = [i for i in ids if not any(u in i for u in unpassend)]
    else:
        antwort = _http_json("https://api.anthropic.com/v1/models?limit=100", None,
                             {"x-api-key": api_key, "anthropic-version": "2023-06-01"},
                             timeout)
        ids = [m["id"] for m in antwort.get("data", []) if "id" in m]
    return sorted(ids)


def ki_parse(text):
    """JSON-Array aus der Antwort lesen -> [(Name, Bedeutung)]."""
    a, b = text.find("["), text.rfind("]")
    if a < 0 or b <= a:
        return []
    try:
        daten = json.loads(text[a:b + 1])
    except json.JSONDecodeError:
        return []
    erg = []
    for d in daten:
        if isinstance(d, dict) and str(d.get("name", "")).strip():
            erg.append((str(d["name"]).strip(), str(d.get("bedeutung", "")).strip()))
        elif isinstance(d, str) and d.strip():
            erg.append((d.strip(), ""))
    return erg


class ModellKette:
    """Fragt das gewählte Modell und weicht bei Fehlern (Limit, Ausfall,
    Zeitüberschreitung, unbrauchbare Antwort) auf die nächsten Modelle aus.
    Ein Modell, das ausgefallen ist, wird in späteren Runden übersprungen."""
    ERSATZ_CODES = {400, 402, 404, 408, 429}

    def __init__(self, anbieter, modelle, melden=None):
        self.anbieter, self.modelle, self.melden = anbieter, list(modelle), melden
        self.i = 0

    @property
    def aktuell(self):
        return self.modelle[min(self.i, len(self.modelle) - 1)]

    def _melde(self, text):
        if self.melden:
            self.melden(text)

    @classmethod
    def ersatzfaehig(cls, fehler):
        c = fehler.code
        return c is not None and (c in cls.ERSATZ_CODES or c >= 500)

    def anfrage(self, prompt, api_key):
        letzter = None
        while self.i < len(self.modelle):
            modell = self.modelle[self.i]
            try:
                text = ki_anfrage(prompt, self.anbieter, api_key, modell)
            except ApiFehler as e:
                if not self.ersatzfaehig(e):
                    raise
                letzter = e
                self.i += 1
                if self.i < len(self.modelle):
                    self._melde(f"{modell} nicht nutzbar ({e}) – wechsle zu "
                                f"{self.modelle[self.i]} …")
                continue
            if not ki_parse(text) and self.i + 1 < len(self.modelle):
                self.i += 1
                self._melde(f"{modell} lieferte keine brauchbare Liste – wechsle zu "
                            f"{self.modelle[self.i]} …")
                continue
            return text
        raise letzter or ApiFehler("Kein Modell erreichbar")


def ki_prompt(wunsch, vor_ziel, toleranz, nachname, nach_wert, ziel, anfang,
              versucht, anzahl, zusatz=""):
    alphabet = ", ".join(f"{b.upper()}={TABELLE[b]}" for b in BUCHSTABEN)
    zeilen = [
        f"Jeder Buchstabe hat einen festen Zahlenwert ({_system}): " + alphabet + ".",
        "Der Wert eines Namens ist die Summe seiner Buchstabenwerte.",
        f"Gesucht werden Vornamen. Wunsch: {wunsch or 'keine besonderen Vorgaben'}.",
    ]
    tol = f" (Toleranz ±{toleranz})" if toleranz else ""
    if nachname:
        zeilen.append(
            f"Der Nachname „{nachname}“ hat den Wert {nach_wert}. Die Gesamtsumme "
            f"soll {ziel}{tol} sein, der Vorname allein also {vor_ziel}{tol}.")
    else:
        zeilen.append(f"Der Vorname soll den Wert {vor_ziel}{tol} haben.")
    if anfang:
        zeilen.append(f"Der Name soll mit „{anfang.upper()}“ beginnen.")
    if versucht:
        nah = sorted(versucht.values(), key=lambda t: abs(t[1] - vor_ziel))[:40]
        zeilen.append("Bisherige Versuche mit der vom Programm exakt berechneten "
                      "Vornamenssumme (nicht wiederholen, aber daraus lernen: "
                      "ähnliche Namen mit einem Buchstaben mehr oder weniger "
                      "können die Zielsumme treffen):")
        zeilen.append("; ".join(f"{n}={s}" for n, s, _ in nah))
    if zusatz:
        zeilen.append(f"Zusätzliche Vorgabe des Nutzers: {zusatz}")
    zeilen.append(
        f"Nenne {anzahl} neue, real existierende Vornamen als JSON-Array: "
        '[{"name": "...", "bedeutung": "sehr kurz"}]. '
        "Rechne die Summe möglichst selbst nach; das Programm prüft sie noch einmal.")
    return "\n".join(zeilen)


def ki_suche(wunsch, ziel, toleranz, api_key, umlaut_ae=True, nachname="",
             nur_vorname=True, anfang="", runden=4, pro_runde=60,
             anfrage=claude_anfrage, fortschritt=None, genug=25,
             abbruch=None, teilergebnis=None, zusatz="", vorwissen=None,
             melden=None):
    """Mehrere Runden: KI schlägt vor, das Programm rechnet und gibt die
    tatsächlichen Summen als Rückmeldung in die nächste Runde.
    Ergebnis: [(Name, Gesamtsumme, Abweichung, Bedeutung)].
    abbruch: threading.Event; ist es gesetzt, endet die Suche und die bis dahin
    gefundenen Treffer werden zurückgegeben. teilergebnis(liste) wird nach
    jeder Runde mit den bisherigen Treffern aufgerufen.
    vorwissen: {Name: Bedeutung} früherer Vorschläge zum selben Wunsch. Sie
    werden sofort gegen die neue Zielsumme geprüft (ohne API-Anfrage); neue
    Vorschläge der KI werden in dieses Dict eingetragen."""
    def sortiert():
        return sorted(treffer.values(), key=lambda t: (abs(t[2]), t[0].lower()))

    def abgebrochen():
        return abbruch is not None and abbruch.is_set()

    def meldung(text):
        if melden:
            melden(text)

    nach_wert = 0 if nur_vorname else wert(nachname, umlaut_ae)
    vor_ziel = ziel - nach_wert
    if vor_ziel < 1:
        raise ValueError("Die Zielsumme ist kleiner als der Wert des Nachnamens.")
    anf = normalisieren(anfang, umlaut_ae)[:1]
    versucht, treffer = {}, {}

    def verarbeite(name, bed, neu):
        key = normalisieren(name, umlaut_ae)
        if not key or key in versucht or (anf and not key.startswith(anf)):
            return
        s = wert(name, umlaut_ae)
        versucht[key] = (name, s, bed)
        gesamt = s + nach_wert
        if abs(gesamt - ziel) <= toleranz:
            treffer[key] = (name, gesamt, gesamt - ziel, bed)
        if neu and vorwissen is not None:
            vorwissen[name] = bed

    if vorwissen:
        for name, bed in list(vorwissen.items()):
            verarbeite(name, bed, False)
        meldung(f"Cache: {len(versucht)} frühere Vorschläge geprüft, "
                f"{len(treffer)} Treffer")
        if treffer and teilergebnis:
            teilergebnis(sortiert())
    for r in range(1, runden + 1):
        if abgebrochen():
            break
        prompt = ki_prompt(wunsch, vor_ziel, toleranz,
                           "" if nur_vorname else nachname, nach_wert, ziel,
                           anf, versucht, pro_runde, zusatz)
        meldung(f"Runde {r}/{runden}: warte auf die KI …")
        antwort = anfrage(prompt, api_key)
        if abgebrochen():
            break
        for name, bed in ki_parse(antwort):
            verarbeite(name, bed, True)
        if fortschritt:
            fortschritt(r, runden, len(treffer))
        if teilergebnis:
            teilergebnis(sortiert())
        if len(treffer) >= genug:
            break
    return sortiert()


# --------------------------------------------------------------------------
# GUI
# --------------------------------------------------------------------------
FARBEN = {
    False: dict(bg="#f0f0f0", fg="#1c1c1c", feld="#ffffff", knopf="#e1e1e1",
                auswahl="#3584e4", auswahl_fg="#ffffff", hinweis="#666666",
                zahl="#1a5fb4", rand="#b0b0b0"),
    True: dict(bg="#2b2b2b", fg="#e8e8e8", feld="#1f1f1f", knopf="#3c3c3c",
               auswahl="#3a6ea5", auswahl_fg="#ffffff", hinweis="#a8a8a8",
               zahl="#7db3ff", rand="#555555"),
}


class Ergebnisliste(ttk.Frame):
    """Ergebnistabelle mit Filter, Sortierung (Klick auf den Spaltenkopf),
    Kopieren, Export (CSV/TXT) und Favoriten (Doppelklick oder Button).
    spalten: [(Titel, Breite, Ausrichtung, Art)], Art: text | int | abw.
    Die erste Spalte enthält den Namen (für Favoriten)."""

    def __init__(self, parent, app, spalten, info_spalte=None, fav_spalte=True,
                 fav_knopf="★ Favorit an/aus"):
        super().__init__(parent)
        self.app, self.spalten, self.info_spalte = app, spalten, info_spalte
        self.fav_spalte = fav_spalte
        self.daten, self.ansicht, self.sortierung = [], [], None

        leiste = ttk.Frame(self)
        leiste.pack(fill="x", pady=(0, 4))
        ttk.Label(leiste, text="Filter:").pack(side="left")
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self.zeige())
        ttk.Entry(leiste, textvariable=self.filter_var, width=16).pack(
            side="left", padx=(4, 10))
        if fav_knopf:
            ttk.Button(leiste, text=fav_knopf,
                       command=self.fav_umschalten).pack(side="left")
        ttk.Button(leiste, text="Kopieren", command=self.kopieren).pack(
            side="left", padx=4)
        ttk.Button(leiste, text="Exportieren …", command=self.exportieren).pack(
            side="left")
        self.zaehler = ttk.Label(leiste, text="", style="Hinweis.TLabel")
        self.zaehler.pack(side="right")

        rahmen = ttk.Frame(self)
        rahmen.pack(fill="both", expand=True)
        ids = (["fav"] if fav_spalte else []) + [f"c{i}" for i in range(len(spalten))]
        self.tv = ttk.Treeview(rahmen, columns=ids, show="headings",
                               selectmode="extended")
        if fav_spalte:
            self.tv.column("fav", width=44, anchor="center", stretch=False)
        for i, (titel, breite, anker, _art) in enumerate(spalten):
            self.tv.column(f"c{i}", width=breite, anchor=anker)
        sb = ttk.Scrollbar(rahmen, orient="vertical", command=self.tv.yview)
        self.tv.configure(yscrollcommand=sb.set)
        self.tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tv.bind("<Double-1>", self._doppelklick)
        self._koepfe()

    # ---- Darstellung
    @staticmethod
    def _zelle(art, v):
        if v is None:
            return "–" if art == "abw" else ""
        if art == "abw":
            return f"{v:+d}" if v else "0"
        return str(v)

    def _koepfe(self):
        def pfeil(i):
            if self.sortierung and self.sortierung[0] == i:
                return " ▼" if self.sortierung[1] else " ▲"
            return ""
        if self.fav_spalte:
            self.tv.heading("fav", text="★" + pfeil(-1),
                            command=lambda: self.sortiere(-1))
        for i, (titel, *_rest) in enumerate(self.spalten):
            self.tv.heading(f"c{i}", text=titel + pfeil(i),
                            command=lambda i=i: self.sortiere(i))

    def _schluessel(self, i, zeile):
        if i == -1:
            return zeile[0] not in self.app.favoriten  # Favoriten zuerst
        v, art = zeile[i], self.spalten[i][3]
        if v is None:
            return (True, 0)
        if art == "abw":
            return (False, abs(v))
        if art == "int":
            return (False, v)
        return (False, str(v).casefold())

    def sortiere(self, i):
        if self.sortierung and self.sortierung[0] == i:
            self.sortierung = (i, not self.sortierung[1])
        else:
            self.sortierung = (i, False)
        self.zeige()

    def setze(self, erg):
        n = len(self.spalten)
        self.daten = [(tuple(z) + (None,) * n)[:n] for z in erg]
        self.zeige()

    def zeige(self):
        auswahl = {self.ansicht[int(i)][0] for i in self.tv.selection()
                   if int(i) < len(self.ansicht)}
        f = self.filter_var.get().strip().casefold()
        zeilen = [z for z in self.daten
                  if not f or f in " ".join(str(x) for x in z if x is not None).casefold()]
        if self.sortierung:
            i, rueck = self.sortierung
            zeilen.sort(key=lambda z: self._schluessel(i, z), reverse=rueck)
        self.ansicht = zeilen
        kinder = self.tv.get_children()
        if kinder:
            self.tv.delete(*kinder)
        for k, z in enumerate(zeilen):
            zellen = [self._zelle(a, v) for (_t, _b, _an, a), v in zip(self.spalten, z)]
            if self.fav_spalte:
                zellen.insert(0, "★" if z[0] in self.app.favoriten else "")
            self.tv.insert("", "end", iid=str(k), values=zellen)
            if z[0] in auswahl:
                self.tv.selection_add(str(k))
        self._koepfe()
        self.zaehler.configure(
            text=f"{len(zeilen)} von {len(self.daten)}" if f else f"{len(zeilen)} Einträge")

    # ---- Aktionen
    def _gewaehlt(self):
        return [self.ansicht[int(i)] for i in self.tv.selection()]

    def _paar(self, zeile):
        info = zeile[self.info_spalte] if self.info_spalte is not None else ""
        return (str(zeile[0]), "" if info is None else str(info))

    def fav_umschalten(self):
        zeilen = self._gewaehlt()
        if not zeilen:
            messagebox.showinfo("Favoriten", "Bitte zuerst einen oder mehrere "
                                "Einträge markieren (oder Doppelklick auf einen Eintrag).")
            return
        self.app.fav_umschalten([self._paar(z) for z in zeilen])

    def _doppelklick(self, ev):
        iid = self.tv.identify_row(ev.y)
        if iid:
            self.tv.selection_set(iid)
            self.app.fav_umschalten([self._paar(self.ansicht[int(iid)])])

    def _zeilen_text(self, zeilen, trenner):
        return "\n".join(trenner.join(
            self._zelle(a, v) for (_t, _b, _an, a), v in zip(self.spalten, z))
            for z in zeilen)

    def kopieren(self):
        zeilen = self._gewaehlt() or self.ansicht
        if not zeilen:
            return
        self.clipboard_clear()
        self.clipboard_append(self._zeilen_text(zeilen, "\t"))
        self.zaehler.configure(text=f"{len(zeilen)} Zeilen kopiert")

    def _csv_zelle(self, art, v):
        text = self._zelle(art, v)
        # Tabellenkalkulationen würden Text mit = + - @ am Anfang als Formel lesen
        if art == "text" and text[:1] in ("=", "+", "-", "@"):
            text = "'" + text
        return text

    def exportieren(self):
        if not self.ansicht:
            messagebox.showinfo("Export", "Keine Ergebnisse zum Exportieren.")
            return
        pfad = filedialog.asksaveasfilename(
            title="Ergebnisse speichern", defaultextension=".csv",
            filetypes=[("CSV (Excel, Semikolon)", "*.csv"), ("Textdatei", "*.txt")])
        if not pfad:
            return
        kopf = [t for t, *_r in self.spalten]
        try:
            if pfad.lower().endswith(".txt"):
                with open(pfad, "w", encoding="utf-8") as fh:
                    fh.write("\t".join(kopf) + "\n"
                             + self._zeilen_text(self.ansicht, "\t") + "\n")
            else:
                with open(pfad, "w", encoding="utf-8-sig", newline="") as fh:
                    w = csv.writer(fh, delimiter=";")
                    w.writerow(kopf)
                    for z in self.ansicht:
                        w.writerow([self._csv_zelle(a, v) for (_t, _b, _an, a), v
                                    in zip(self.spalten, z)])
        except OSError as e:
            messagebox.showerror("Export", f"Datei konnte nicht geschrieben werden:\n{e}")
            return
        self.zaehler.configure(text=f"{len(self.ansicht)} Zeilen exportiert")


class App(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=10)
        self.master = master
        self.pack(fill="both", expand=True)
        self.eigene_woerter = []
        self.eigene_namen = []

        master.title("Primosophie")
        master.geometry("960x920")
        master.minsize(780, 620)

        self._cfg = einstellungen_laden()
        setze_system(self._cfg.get("system"))
        self.favoriten = favoriten_laden()
        self.verlauf = verlauf_laden()
        self.listen = []
        self.umlaut = tk.BooleanVar(value=True)
        self.dunkel = tk.BooleanVar(value=bool(self._cfg.get("dunkel", False)))
        self.schrift = tk.StringVar(value=str(self._cfg.get("schrift", 10)))
        self.system = tk.StringVar(value=_system)

        kopf = ttk.LabelFrame(self, text="Einstellungen", padding=8)
        kopf.pack(fill="x")
        ttk.Checkbutton(kopf, text="Umlaute auflösen (ä → ae, ö → oe, ü → ue); "
                                    "sonst ä → a usw.",
                        variable=self.umlaut).grid(row=0, column=0, sticky="w")
        ttk.Button(kopf, text="Wortliste laden …",
                   command=self.woerter_laden).grid(row=0, column=1, padx=12)
        self.status_w = ttk.Label(kopf, text=f"{len(WOERTER)} Wörter eingebaut")
        self.status_w.grid(row=0, column=2)
        ttk.Button(kopf, text="Alphabet anzeigen",
                   command=self.alphabet).grid(row=0, column=3, padx=12)
        z2 = ttk.Frame(kopf)
        z2.grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Label(z2, text="Buchstabenwerte:").pack(side="left")
        sc = ttk.Combobox(z2, textvariable=self.system, values=list(SYSTEME),
                          state="readonly", width=34)
        sc.pack(side="left", padx=6)
        sc.bind("<<ComboboxSelected>>", lambda _e: self.system_gewechselt())
        ttk.Checkbutton(z2, text="Dunkelmodus", variable=self.dunkel,
                        command=self.anwenden_design).pack(side="left", padx=(16, 6))
        ttk.Label(z2, text="Schrift:").pack(side="left", padx=(10, 0))
        sp = ttk.Spinbox(z2, from_=8, to=24, width=4, textvariable=self.schrift,
                         command=self.anwenden_design)
        sp.pack(side="left", padx=6)
        sp.bind("<Return>", lambda _e: self.anwenden_design())
        sp.bind("<FocusOut>", lambda _e: self.anwenden_design())

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, pady=(10, 0))
        self._tab_wort()
        self._tab_zahl()
        self._tab_namen()
        self._tab_liste()
        self._tab_vergleich()
        self._tab_favoriten()
        self._text_widgets = [self.w_aus, self.v_aus, self.l_eingabe]
        self.nb.bind("<<NotebookTabChanged>>", lambda _e: self.fav_tab_fuellen())
        self.fav_tab_fuellen()
        self.anwenden_design(speichern=False)

    # ---------------- Hilfen ----------------
    def ae(self):
        return self.umlaut.get()

    def alle_woerter(self):
        return list(WOERTER) + list(NAMEN_W) + list(NAMEN_M) + \
            self.eigene_woerter

    def alphabet(self):
        zeilen = ["  ".join(f"{b.upper()}={TABELLE[b]}" for b in BUCHSTABEN[i:i + 7])
                  for i in range(0, 26, 7)]
        messagebox.showinfo(f"Buchstabenwerte – {_system}", "\n".join(zeilen))

    def woerter_laden(self):
        pfad = filedialog.askopenfilename(
            title="Wortliste wählen (eine Zeile pro Wort)",
            filetypes=[("Textdateien", "*.txt *.csv"), ("Alle Dateien", "*.*")])
        if not pfad:
            return
        try:
            self.eigene_woerter = lade_liste(pfad)
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror("Fehler", f"Datei konnte nicht gelesen werden:\n{e}")
            return
        self.status_w.configure(
            text=f"{len(WOERTER)} + {len(self.eigene_woerter)} eigene Wörter")

    @staticmethod
    def _text_widget(parent, hoehe=18):
        t = tk.Text(parent, wrap="word", height=hoehe, state="disabled",
                    font=("TkDefaultFont", 10), padx=8, pady=8)
        t.tag_configure("titel", font=("TkDefaultFont", 11, "bold"))
        t.tag_configure("zahl", font=("TkDefaultFont", 12, "bold"),
                        foreground="#1a5fb4")
        t.tag_configure("hinweis", foreground="#666666")
        return t

    @staticmethod
    def _schreibe(widget, text, tag=None):
        widget.configure(state="normal")
        widget.insert("end", text, tag)
        widget.configure(state="disabled")

    @staticmethod
    def _leeren(widget):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.configure(state="disabled")

    def _neue_liste(self, parent, spalten, **kw):
        liste = Ergebnisliste(parent, self, spalten, **kw)
        self.listen.append(liste)
        return liste

    def _treffer_tabelle(self, parent, info=False):
        spalten = [("Eintrag", 240, "w", "text"), ("Summe", 80, "center", "int"),
                   ("Abweichung", 90, "center", "abw")]
        if info:
            spalten.append(("Bedeutung", 300, "w", "text"))
        liste = self._neue_liste(parent, spalten, info_spalte=3 if info else None)
        return liste, liste

    @staticmethod
    def _fuelle(tv, erg):
        tv.setze(erg)

    # ---------------- Tab 1: Wort berechnen ----------------
    def _tab_wort(self):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text="Wort berechnen")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        zeile.columnconfigure(1, weight=1)
        self.w_eingabe = tk.StringVar()
        ttk.Label(zeile, text="Wort / Name:").grid(row=0, column=0, sticky="w")
        e = ttk.Entry(zeile, textvariable=self.w_eingabe)
        e.grid(row=0, column=1, sticky="ew", padx=6)
        e.bind("<Return>", lambda _ev: self.berechnen())
        ttk.Button(zeile, text="Berechnen", command=self.berechnen).grid(row=0, column=2)

        self.w_aus = self._text_widget(f)
        self.w_aus.pack(fill="both", expand=True, pady=(8, 0))

    def berechnen(self):
        text = self.w_eingabe.get().strip()
        self._leeren(self.w_aus)
        if not normalisieren(text, self.ae()):
            messagebox.showinfo("Eingabe", "Bitte ein Wort oder einen Namen eingeben.")
            return
        a = self.w_aus
        teile = zerlegung(text, self.ae())
        s = sum(w for _, w in teile)
        self._schreibe(a, f"{text}\n", "titel")
        self._schreibe(a, " + ".join(f"{b}({w})" for b, w in teile) + "\n\n", "hinweis")
        self._schreibe(a, "Primosophischer Wert: ", "titel")
        self._schreibe(a, f"{s}\n", "zahl")
        art = "Primzahl" if ist_prim(s) else "keine Primzahl"
        self._schreibe(a, f"   {art}; Primfaktoren: {faktoren_text(s)}\n")
        self._schreibe(a, f"   Quersumme: {quersumme(s)}\n\n")

        woerter = text.split()
        if len(woerter) > 1:
            self._schreibe(a, "Einzelne Wörter: ", "titel")
            self._schreibe(a, ", ".join(f"{w} = {wert(w, self.ae())}" for w in woerter) + "\n\n")

        gleiche = [t for t in finde(self.alle_woerter(), s, 0, self.ae())
                   if normalisieren(t[0], self.ae()) != normalisieren(text, self.ae())]
        self._schreibe(a, "Wörter mit gleichem Wert: ", "titel")
        if gleiche:
            self._schreibe(a, ", ".join(t[0] for t in gleiche[:60]) + "\n")
        else:
            self._schreibe(a, "keine in der Liste (Wortliste laden für mehr)\n", "hinweis")

    # ---------------- Tab 2: Zahl -> Wörter ----------------
    def _tab_zahl(self):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text="Zahl → Wörter")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        self.z_zahl = tk.StringVar(value="999")
        self.z_tol = tk.StringVar(value="0")
        ttk.Label(zeile, text="Zahl:").pack(side="left")
        e = ttk.Entry(zeile, textvariable=self.z_zahl, width=10)
        e.pack(side="left", padx=6)
        e.bind("<Return>", lambda _ev: self.suche_zahl())
        ttk.Label(zeile, text="Toleranz ±").pack(side="left", padx=(12, 0))
        ttk.Spinbox(zeile, from_=0, to=50, textvariable=self.z_tol,
                    width=5).pack(side="left", padx=6)
        ttk.Button(zeile, text="Wörter suchen", command=self.suche_zahl).pack(side="left", padx=12)

        self.z_info = ttk.Label(f, text="", wraplength=780, style="Hinweis.TLabel")
        self.z_info.pack(fill="x", pady=8)
        rahmen, self.z_tv = self._treffer_tabelle(f)
        rahmen.pack(fill="both", expand=True)

    def suche_zahl(self):
        try:
            n = int(self.z_zahl.get())
            tol = int(self.z_tol.get() or 0)
        except ValueError:
            messagebox.showwarning("Eingabe", "Bitte ganze Zahlen eingeben.")
            return
        art = "Primzahl" if ist_prim(n) else "keine Primzahl"
        self.z_info.configure(
            text=f"{n}: {art}; Primfaktoren {faktoren_text(n)}; Quersumme {quersumme(n)}")
        erg = finde(self.alle_woerter(), n, tol, self.ae())
        self._fuelle(self.z_tv, erg)
        if not erg:
            self.z_info.configure(text=self.z_info.cget("text") +
                                  "  –  keine Wörter gefunden (Toleranz erhöhen oder Wortliste laden)")

    # ---------------- Tab 3: Namen vorschlagen ----------------
    def _tab_namen(self):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text="Namen vorschlagen")
        self._namen_tab = f
        opt = ttk.LabelFrame(f, text="Wunschkriterien", padding=8)
        opt.pack(fill="x")

        self.n_ziel = tk.StringVar(value="211")
        self.n_tol = tk.StringVar(value="0")
        self.n_nach = tk.StringVar()
        self.n_anf = tk.StringVar()
        self.n_modus = tk.StringVar(value="Nur Vorname")
        self.n_geschl = tk.StringVar(value="alle")

        ttk.Label(opt, text="Zielsumme:").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(opt, textvariable=self.n_ziel, width=8).grid(row=0, column=1, sticky="w", padx=6)
        ttk.Label(opt, text="Toleranz ±").grid(row=0, column=2, sticky="e")
        ttk.Spinbox(opt, from_=0, to=50, textvariable=self.n_tol,
                    width=5).grid(row=0, column=3, sticky="w", padx=6)

        ttk.Label(opt, text="Summe gilt für:").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Combobox(opt, textvariable=self.n_modus, width=20, state="readonly",
                     values=["Nur Vorname", "Vorname + Nachname"]
                     ).grid(row=1, column=1, columnspan=2, sticky="w", padx=6)
        ttk.Label(opt, text="Nachname:").grid(row=1, column=3, sticky="e")
        ttk.Entry(opt, textvariable=self.n_nach, width=20).grid(row=1, column=4, padx=6)

        ttk.Label(opt, text="Beginnt mit:").grid(row=2, column=0, sticky="w", pady=3)
        ttk.Entry(opt, textvariable=self.n_anf, width=4).grid(row=2, column=1, sticky="w", padx=6)
        ttk.Label(opt, text="Geschlecht:").grid(row=2, column=2, sticky="e")
        ttk.Combobox(opt, textvariable=self.n_geschl, width=10, state="readonly",
                     values=["alle", "weiblich", "männlich"]
                     ).grid(row=2, column=3, sticky="w", padx=6)
        ttk.Button(opt, text="Eigene Namensliste …",
                   command=self.namen_laden).grid(row=2, column=4, padx=6)

        ki = ttk.LabelFrame(f, text="KI-Vorschläge", padding=8)
        ki.pack(fill="x", pady=(8, 0))
        ki.columnconfigure(1, weight=1)
        self.k_wunsch = tk.StringVar()
        self.k_runden = tk.StringVar(value=str(self._cfg.get("runden", 4)))
        self.k_zusatz = tk.StringVar(value=str(self._cfg.get("zusatz", "")))
        self.k_auto = tk.BooleanVar(value=bool(self._cfg.get("auto", True)))
        self.k_cache = tk.BooleanVar(value=bool(self._cfg.get("cache", True)))
        # Gespeicherte Schlüssel (Schlüsselbund oder Datei), Umgebungsvariable hat Vorrang
        gespeichert = schluessel_laden(self._cfg)
        self._abgelegt = {a for a, k in gespeichert.items() if k}
        self._modelle = dict(self._cfg.get("modelle", {})) \
            if isinstance(self._cfg.get("modelle"), dict) else {}
        self._modell_ids = {a: list(STANDARD_MODELLE[a]) for a in ANBIETER}
        start = self._cfg.get("anbieter")
        if start not in ANBIETER:
            start = ANBIETER[0]
        self._keys = {a: os.environ.get(ANBIETER_ENV[a], "") or gespeichert.get(a, "")
                      for a in ANBIETER}
        self.k_speichern = tk.BooleanVar(value=any(gespeichert.values()))
        self.k_anbieter = tk.StringVar(value=start)
        self.k_modell = tk.StringVar(
            value=self._modelle.get(start) or STANDARD_MODELLE[start][0])
        self._akt_anbieter = start
        self.k_key = tk.StringVar(value=self._keys[start])
        self.k_abbruch = None
        self.k_queue = None
        self.k_teil = []
        self._lauf_info = {}
        self._lauf_vorwissen = None
        self._lauf_schluessel = ""

        ttk.Label(ki, text="Wunsch:").grid(row=0, column=0, sticky="w")
        ttk.Entry(ki, textvariable=self.k_wunsch).grid(
            row=0, column=1, columnspan=4, sticky="ew", padx=6)
        ttk.Label(ki, text="z. B. französische Mädchennamen mit der Bedeutung Stärke",
                  style="Hinweis.TLabel").grid(row=1, column=1, columnspan=4,
                                               sticky="w", padx=6)
        ttk.Label(ki, text="Anbieter:").grid(row=2, column=0, sticky="w", pady=3)
        cb = ttk.Combobox(ki, textvariable=self.k_anbieter, values=ANBIETER,
                          state="readonly", width=20)
        cb.grid(row=2, column=1, sticky="w", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda _ev: self.anbieter_gewechselt())
        ttk.Label(ki, text="Modell:").grid(row=2, column=2, sticky="e")
        self.k_modell_cb = ttk.Combobox(
            ki, textvariable=self.k_modell, width=26, values=self._modell_ids[start])
        self.k_modell_cb.grid(row=2, column=3, padx=6)
        ttk.Button(ki, text="Modelle laden",
                   command=self.modelle_holen).grid(row=2, column=4, padx=6)
        ttk.Label(ki, text="API-Schlüssel:").grid(row=3, column=0, sticky="w", pady=3)
        ttk.Entry(ki, textvariable=self.k_key, show="•").grid(
            row=3, column=1, sticky="ew", padx=6)
        ttk.Label(ki, text="Runden:").grid(row=3, column=2, sticky="e")
        ttk.Spinbox(ki, from_=1, to=8, textvariable=self.k_runden,
                    width=4).grid(row=3, column=3, sticky="w", padx=6)
        self.k_knopf = ttk.Button(ki, text="Mit KI suchen", command=self.ki_starten)
        self.k_knopf.grid(row=3, column=4, padx=6)
        ort = ("im Schlüsselbund des Systems" if tresor_verfuegbar() else
               "unverschlüsselt in ~/.primosophie.json")
        ttk.Checkbutton(
            ki, text=f"Schlüssel speichern ({ort})", variable=self.k_speichern,
            command=self.einstellungen_sichern
        ).grid(row=4, column=0, columnspan=4, sticky="w", pady=(2, 0))
        self.k_stop = ttk.Button(ki, text="Abbrechen", command=self.ki_abbrechen,
                                 state="disabled")
        self.k_stop.grid(row=4, column=4, padx=6, pady=(2, 0))
        ttk.Label(ki, text="Zusatz:").grid(row=5, column=0, sticky="w", pady=3)
        ttk.Entry(ki, textvariable=self.k_zusatz).grid(
            row=5, column=1, columnspan=3, sticky="ew", padx=6)
        ttk.Button(ki, text="Verlauf …", command=self.verlauf_dialog).grid(
            row=5, column=4, padx=6)
        opt2 = ttk.Frame(ki)
        opt2.grid(row=6, column=0, columnspan=5, sticky="w")
        ttk.Checkbutton(opt2, text="Bei Fehlern anderes Modell versuchen (OpenRouter/Ollama)",
                        variable=self.k_auto).pack(side="left")
        ttk.Checkbutton(opt2, text="Frühere Vorschläge wiederverwenden (Cache)",
                        variable=self.k_cache).pack(side="left", padx=(16, 0))
        self.k_prog = ttk.Progressbar(ki, mode="determinate", maximum=4, value=0)
        self.k_prog.grid(row=7, column=0, columnspan=5, sticky="ew", pady=(6, 0))
        self.k_kosten = ttk.Label(ki, text="", style="Hinweis.TLabel")
        self.k_kosten.grid(row=8, column=0, columnspan=5, sticky="w", pady=(2, 0))
        self.k_runden.trace_add("write", lambda *_: self.kosten_hinweis())
        self.kosten_hinweis()

        knopf = ttk.Frame(f)
        knopf.pack(fill="x", pady=8)
        ttk.Button(knopf, text="Aus Liste suchen", command=self.suche_namen).pack(side="left")
        self.n_status = ttk.Label(knopf, text="")
        self.n_status.pack(side="left", padx=12)
        rahmen, self.n_tv = self._treffer_tabelle(f, info=True)
        rahmen.pack(fill="both", expand=True)

    def namen_laden(self):
        pfad = filedialog.askopenfilename(
            title="Namensliste wählen (eine Zeile pro Name)",
            filetypes=[("Textdateien", "*.txt *.csv"), ("Alle Dateien", "*.*")])
        if not pfad:
            return
        try:
            self.eigene_namen = lade_liste(pfad)
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror("Fehler", f"Datei konnte nicht gelesen werden:\n{e}")
            return
        self.n_status.configure(text=f"{len(self.eigene_namen)} eigene Namen geladen")

    def suche_namen(self):
        try:
            ziel = int(self.n_ziel.get())
            tol = int(self.n_tol.get() or 0)
        except ValueError:
            messagebox.showwarning("Eingabe", "Bitte ganze Zahlen eingeben.")
            return
        g = self.n_geschl.get()
        namen = list(self.eigene_namen)
        if g in ("alle", "weiblich"):
            namen += NAMEN_W
        if g in ("alle", "männlich"):
            namen += NAMEN_M
        erg = finde(namen, ziel, tol, self.ae(), self.n_anf.get(),
                    self.n_nach.get(), self.n_modus.get() == "Nur Vorname")
        self._fuelle(self.n_tv, erg)
        self.n_status.configure(text=f"{len(erg)} Treffer für {ziel}" +
                                (f" (±{tol})" if tol else ""))

    def anbieter_gewechselt(self):
        """Schlüssel und Modellvorschläge des gewählten Anbieters laden."""
        self._keys[self._akt_anbieter] = self.k_key.get().strip()
        self._modelle[self._akt_anbieter] = self.k_modell.get().strip()
        neu = self.k_anbieter.get()
        self._akt_anbieter = neu
        self.k_key.set(self._keys.get(neu, ""))
        self.k_modell_cb.configure(values=self._modell_ids[neu])
        self.k_modell.set(self._modelle.get(neu) or STANDARD_MODELLE[neu][0])
        self.kosten_hinweis()
        self.einstellungen_sichern()

    def _schrift(self):
        try:
            return max(8, min(24, int(self.schrift.get())))
        except ValueError:
            return 10

    def einstellungen_sichern(self, meldung=True):
        """Anbieter, Modelle, Oberfläche und (wenn gewünscht) Schlüssel speichern."""
        self._keys[self._akt_anbieter] = self.k_key.get().strip()
        self._modelle[self._akt_anbieter] = self.k_modell.get().strip()
        try:
            runden = max(1, min(8, int(self.k_runden.get() or 4)))
        except ValueError:
            runden = 4
        daten = {"anbieter": self._akt_anbieter, "modelle": self._modelle,
                 "dunkel": bool(self.dunkel.get()), "schrift": self._schrift(),
                 "system": _system, "auto": bool(self.k_auto.get()),
                 "cache": bool(self.k_cache.get()),
                 "zusatz": self.k_zusatz.get().strip(), "runden": runden}
        if self.k_speichern.get():
            # Schlüssel aus Umgebungsvariablen nicht ablegen
            keys = {a: k for a, k in self._keys.items()
                    if k and k != os.environ.get(ANBIETER_ENV[a], "")}
        else:
            keys = {}
        ort, datei_keys = schluessel_ablegen(keys, self._abgelegt)
        self._abgelegt = set(keys) if ort == "Schlüsselbund" else set()
        if datei_keys:
            daten["keys"] = datei_keys
        ok = einstellungen_speichern(daten)
        if meldung and not ok:
            messagebox.showwarning("Speichern", "Einstellungen konnten nicht nach "
                                   f"{EINSTELLUNGEN} geschrieben werden.")
        return ok

    def modelle_holen(self):
        anbieter = self.k_anbieter.get()
        key = self.k_key.get().strip()
        if not key and anbieter not in OHNE_SCHLUESSEL:
            messagebox.showinfo("API-Schlüssel", f"Bitte zuerst den Schlüssel für {anbieter} eintragen.")
            return
        self.n_status.configure(text="Lade Modellliste …")
        self.master.update_idletasks()
        try:
            ids = modelle_laden(anbieter, key)
        except RuntimeError as e:
            self.n_status.configure(text="")
            messagebox.showerror("Modelle laden", str(e))
            return
        if not ids:
            self.n_status.configure(text="Keine Modelle gefunden")
            return
        self._modell_ids[anbieter] = ids
        self.k_modell_cb.configure(values=ids)
        if self.k_modell.get() not in ids:
            self.k_modell.set(ids[0])
        self.einstellungen_sichern(meldung=False)
        self.n_status.configure(text=f"{len(ids)} Modelle von {anbieter} geladen")

    def kosten_hinweis(self):
        a = self.k_anbieter.get()
        try:
            n = max(1, min(8, int(self.k_runden.get() or 4)))
        except ValueError:
            n = 4
        if a == "Ollama (lokal)":
            t = "Lokal: keine Kosten, die Dauer hängt von deinem Rechner ab."
        elif a == "OpenRouter (free)":
            t = (f"Kostenlose Modelle (:free), bis zu {n} Anfragen; "
                 "Limits pro Minute/Tag sind möglich.")
        else:
            t = (f"Bezahlter Anbieter: bis zu {n} Anfragen (eine pro Runde), "
                 "die Kosten trägt dein Konto.")
        self.k_kosten.configure(text=t)

    # ---- KI-Suche (läuft im Hintergrund, damit die Oberfläche nicht einfriert)
    def ki_starten(self):
        if str(self.k_knopf.cget("state")) == "disabled":
            return  # es läuft schon eine Suche
        try:
            ziel = int(self.n_ziel.get())
            tol = int(self.n_tol.get() or 0)
            runden = max(1, min(8, int(self.k_runden.get() or 4)))
        except ValueError:
            messagebox.showwarning("Eingabe", "Bitte ganze Zahlen eingeben.")
            return
        anbieter = self.k_anbieter.get()
        modell = self.k_modell.get().strip()
        key = self.k_key.get().strip()
        if (not key and anbieter not in OHNE_SCHLUESSEL) or not modell:
            messagebox.showinfo(
                "KI-Zugang",
                f"Bitte API-Schlüssel und Modell für {anbieter} angeben. "
                "Optional lässt er sich über das Häkchen speichern; alternativ "
                f"die Umgebungsvariable {ANBIETER_ENV[anbieter]} setzen.")
            return
        self.einstellungen_sichern()
        wunsch = self.k_wunsch.get().strip()
        zusatz = self.k_zusatz.get().strip()
        nur_vorname = self.n_modus.get() == "Nur Vorname"
        nachname = self.n_nach.get().strip()
        ereignis = threading.Event()
        q = queue.Queue()
        self.k_abbruch, self.k_queue, self.k_teil = ereignis, q, []
        # Cache: frühere Vorschläge zum selben Wunsch
        self._lauf_schluessel = wunsch_schluessel(wunsch)
        self._lauf_vorwissen = None
        if self.k_cache.get():
            self._lauf_vorwissen = dict(cache_laden().get(self._lauf_schluessel, {}))
        # Modell bzw. Kette aus Ersatzmodellen
        hinweis = ""
        if anbieter in CHAT_BASIS and self.k_auto.get():
            liste = [modell] + [m for m in self._modell_ids.get(anbieter, [])
                                if m != modell][:5]
            kette = ModellKette(anbieter, liste,
                                melden=lambda t: q.put(("status", t)))
            anfrage = lambda prompt, k: kette.anfrage(prompt, k)
            if len(liste) == 1:
                hinweis = " (Tipp: „Modelle laden“ liefert Ersatzmodelle für Fehlerfälle)"
        else:
            anfrage = lambda prompt, k: ki_anfrage(prompt, anbieter, k, modell)
        self._lauf_info = dict(
            wunsch=wunsch, ziel=ziel, toleranz=tol, nur_vorname=nur_vorname,
            nachname=nachname, anfang=self.n_anf.get(), runden=runden,
            zusatz=zusatz, anbieter=anbieter, modell=modell)
        args = dict(wunsch=wunsch, ziel=ziel, toleranz=tol,
                    api_key=key, umlaut_ae=self.ae(), nachname=nachname,
                    nur_vorname=nur_vorname, anfang=self.n_anf.get(), runden=runden,
                    anfrage=anfrage, abbruch=ereignis, zusatz=zusatz,
                    teilergebnis=lambda e: q.put(("teil", e)),
                    vorwissen=self._lauf_vorwissen,
                    melden=lambda t: q.put(("status", t)))
        self.k_prog.configure(maximum=runden, value=0)
        self.k_knopf.configure(state="disabled")
        self.k_stop.configure(state="normal")
        self.n_status.configure(text=f"KI sucht ({anbieter}, {modell}) …{hinweis}")
        threading.Thread(target=self._ki_worker, args=(args, q), daemon=True).start()
        self.after(150, self._ki_poll, q)

    def ki_abbrechen(self):
        """Suche sofort beenden. Eine gerade laufende Anfrage an den Anbieter
        wird nicht mehr abgewartet; ihr Ergebnis wird verworfen."""
        if self.k_abbruch is None:
            return
        self.k_abbruch.set()
        self.k_abbruch = self.k_queue = None  # Poll-Schleife endet damit
        self._ki_ende()
        self._cache_sichern()
        if self.k_teil:
            self._fuelle(self.n_tv, self.k_teil)
            self._verlauf_eintragen(len(self.k_teil))
        self.n_status.configure(
            text=f"Abgebrochen – {len(self.k_teil)} Treffer aus den fertigen Runden")

    def _ki_ende(self):
        self.k_knopf.configure(state="normal")
        self.k_stop.configure(state="disabled")

    def _ki_worker(self, args, q):
        def fortschritt(r, n, t):
            q.put(("prog", r))
            q.put(("status", f"Runde {r}/{n}: {t} Treffer bisher"))
        try:
            erg = ki_suche(fortschritt=fortschritt, **args)
            q.put(("fertig", erg))
        except Exception as e:  # Fehler an die Oberfläche weiterreichen
            q.put(("fehler", str(e)))

    def _ki_poll(self, q):
        if q is not self.k_queue:  # Lauf wurde abgebrochen oder ersetzt
            return
        try:
            while True:
                art, daten = q.get_nowait()
                if art == "status":
                    self.n_status.configure(text=daten)
                elif art == "prog":
                    self.k_prog.configure(value=daten)
                elif art == "teil":
                    self.k_teil = daten
                    self._fuelle(self.n_tv, daten)
                elif art == "fertig":
                    self._fuelle(self.n_tv, daten)
                    self.n_status.configure(
                        text=f"{len(daten)} KI-Treffer, Summen vom Programm geprüft"
                        if daten else "Keine Treffer – mehr Runden oder Toleranz versuchen")
                    self._ki_ende()
                    self._cache_sichern()
                    self._verlauf_eintragen(len(daten))
                    return
                elif art == "fehler":
                    messagebox.showerror("KI-Suche", daten)
                    self.n_status.configure(text="")
                    self._ki_ende()
                    self._cache_sichern()
                    return
        except queue.Empty:
            pass
        self.after(150, self._ki_poll, q)

    # ---- Cache und Verlauf
    def _cache_sichern(self):
        vw = self._lauf_vorwissen
        if vw is None:
            return
        self._lauf_vorwissen = None
        for _ in range(5):
            try:
                kopie = dict(vw)
                break
            except RuntimeError:  # Worker schreibt gerade
                time.sleep(0.01)
        else:
            return
        cache = cache_laden()
        cache.pop(self._lauf_schluessel, None)
        cache[self._lauf_schluessel] = kopie
        cache_speichern(cache)

    def _verlauf_eintragen(self, anzahl):
        if not self._lauf_info:
            return
        eintrag = dict(self._lauf_info, zeit=time.strftime("%d.%m.%Y %H:%M"),
                       treffer=anzahl)
        self._lauf_info = {}
        self.verlauf.append(eintrag)
        del self.verlauf[:-50]
        verlauf_speichern(self.verlauf)

    def verlauf_uebernehmen(self, e):
        self.nb.select(self._namen_tab)
        self.k_wunsch.set(e.get("wunsch", ""))
        self.n_ziel.set(str(e.get("ziel", "")))
        self.n_tol.set(str(e.get("toleranz", 0)))
        self.n_modus.set("Nur Vorname" if e.get("nur_vorname", True)
                         else "Vorname + Nachname")
        self.n_nach.set(e.get("nachname", ""))
        self.n_anf.set(e.get("anfang", ""))
        self.k_runden.set(str(e.get("runden", 4)))
        self.k_zusatz.set(e.get("zusatz", ""))
        if e.get("anbieter") in ANBIETER:
            self.k_anbieter.set(e["anbieter"])
            self.anbieter_gewechselt()
            if e.get("modell"):
                self.k_modell.set(e["modell"])

    def verlauf_dialog(self):
        win = tk.Toplevel(self.master)
        win.title("Suchverlauf")
        win.geometry("780x380")
        win.transient(self.master)
        win.configure(background=FARBEN[bool(self.dunkel.get())]["bg"])
        rahmen = ttk.Frame(win, padding=8)
        rahmen.pack(fill="both", expand=True)
        spalten = [("zeit", "Zeit", 120), ("wunsch", "Wunsch", 260),
                   ("ziel", "Ziel", 60), ("anbieter", "Anbieter · Modell", 250),
                   ("treffer", "Treffer", 60)]
        tv = ttk.Treeview(rahmen, columns=[c[0] for c in spalten], show="headings",
                          selectmode="browse")
        for sp, titel, breite in spalten:
            tv.heading(sp, text=titel)
            tv.column(sp, width=breite, anchor="w")
        eintraege = list(reversed(self.verlauf))  # neueste zuerst
        for i, e in enumerate(eintraege):
            tv.insert("", "end", iid=str(i), values=(
                e.get("zeit", ""), e.get("wunsch") or "(kein Wunsch)",
                e.get("ziel", ""), f"{e.get('anbieter', '')} · {e.get('modell', '')}",
                e.get("treffer", "")))
        tv.pack(fill="both", expand=True)

        def gewaehlt():
            sel = tv.selection()
            return eintraege[int(sel[0])] if sel else None

        def uebernehmen():
            e = gewaehlt()
            if e:
                win.destroy()
                self.verlauf_uebernehmen(e)

        def erneut():
            e = gewaehlt()
            if e:
                win.destroy()
                self.verlauf_uebernehmen(e)
                self.ki_starten()

        def leeren():
            if messagebox.askyesno("Verlauf", "Den gesamten Verlauf löschen?", parent=win):
                self.verlauf.clear()
                verlauf_speichern([])
                eintraege.clear()
                kinder = tv.get_children()
                if kinder:
                    tv.delete(*kinder)

        tv.bind("<Double-1>", lambda _e: uebernehmen())
        knoepfe = ttk.Frame(rahmen)
        knoepfe.pack(fill="x", pady=(8, 0))
        ttk.Button(knoepfe, text="Übernehmen", command=uebernehmen).pack(side="left")
        ttk.Button(knoepfe, text="Erneut suchen", command=erneut).pack(side="left", padx=6)
        ttk.Button(knoepfe, text="Verlauf leeren", command=leeren).pack(side="left")
        ttk.Button(knoepfe, text="Schließen", command=win.destroy).pack(side="right")

    # ---- Favoriten
    def fav_umschalten(self, paare):
        for name, info in paare:
            if name in self.favoriten:
                del self.favoriten[name]
            else:
                self.favoriten[name] = info
        favoriten_speichern(self.favoriten)
        self.fav_aktualisieren()

    def fav_aktualisieren(self):
        for liste in self.listen:
            liste.zeige()
        self.fav_tab_fuellen()

    def fav_tab_fuellen(self):
        zeilen = []
        for name, info in self.favoriten.items():
            s = wert(name, self.ae())
            zeilen.append((name, s, faktoren_text(s), info))
        self.fav_liste.setze(zeilen)

    # ---- Buchstabenwerte und Design
    def system_gewechselt(self):
        setze_system(self.system.get())
        for liste in (self.z_tv, self.n_tv, self.l_liste):
            liste.setze([])
        self.z_info.configure(text="")
        self._leeren(self.w_aus)
        self._leeren(self.v_aus)
        self.n_status.configure(text="Buchstabenwerte geändert – bitte neu suchen")
        self.l_status.configure(text="")
        self.fav_tab_fuellen()
        self.einstellungen_sichern(meldung=False)

    def _alle_widgets(self, w):
        for kind in w.winfo_children():
            yield kind
            yield from self._alle_widgets(kind)

    def anwenden_design(self, speichern=True):
        """Farben (hell/dunkel) und Schriftgröße für alle Widgets setzen."""
        c = FARBEN[bool(self.dunkel.get())]
        n = self._schrift()
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont",
                     "TkHeadingFont", "TkCaptionFont", "TkTooltipFont"):
            try:
                tkfont.nametofont(name).configure(size=n)
            except tk.TclError:
                pass
        fam = tkfont.nametofont("TkDefaultFont").actual("family")
        st = ttk.Style(self.master)
        st.configure(".", background=c["bg"], foreground=c["fg"],
                     fieldbackground=c["feld"], bordercolor=c["rand"],
                     troughcolor=c["knopf"], insertcolor=c["fg"],
                     lightcolor=c["bg"], darkcolor=c["bg"])
        st.configure("TButton", background=c["knopf"], foreground=c["fg"])
        st.map("TButton", background=[("active", c["auswahl"]), ("disabled", c["bg"])],
               foreground=[("disabled", c["hinweis"])])
        st.configure("TEntry", fieldbackground=c["feld"], foreground=c["fg"])
        st.configure("TSpinbox", fieldbackground=c["feld"], foreground=c["fg"],
                     arrowcolor=c["fg"], background=c["knopf"])
        st.configure("TCombobox", fieldbackground=c["feld"], foreground=c["fg"],
                     arrowcolor=c["fg"], background=c["knopf"])
        st.map("TCombobox", fieldbackground=[("readonly", c["feld"])],
               foreground=[("readonly", c["fg"])],
               selectbackground=[("readonly", c["feld"])],
               selectforeground=[("readonly", c["fg"])])
        st.configure("TCheckbutton", background=c["bg"], foreground=c["fg"])
        st.map("TCheckbutton", background=[("active", c["bg"])],
               indicatorcolor=[("selected", c["auswahl"]), ("!selected", c["feld"])])
        st.configure("TLabelframe", background=c["bg"], bordercolor=c["rand"])
        st.configure("TLabelframe.Label", background=c["bg"], foreground=c["fg"])
        st.configure("TNotebook", background=c["bg"], bordercolor=c["rand"])
        st.configure("TNotebook.Tab", background=c["knopf"], foreground=c["fg"])
        st.map("TNotebook.Tab", background=[("selected", c["bg"])],
               foreground=[("selected", c["fg"])])
        st.configure("Treeview", background=c["feld"], fieldbackground=c["feld"],
                     foreground=c["fg"], rowheight=int(n * 2.1))
        st.map("Treeview", background=[("selected", c["auswahl"])],
               foreground=[("selected", c["auswahl_fg"])])
        st.configure("Treeview.Heading", background=c["knopf"], foreground=c["fg"])
        st.map("Treeview.Heading", background=[("active", c["auswahl"])])
        st.configure("Vertical.TScrollbar", background=c["knopf"], troughcolor=c["bg"],
                     arrowcolor=c["fg"], bordercolor=c["rand"])
        st.configure("Horizontal.TProgressbar", background=c["auswahl"],
                     troughcolor=c["knopf"])
        st.configure("Hinweis.TLabel", foreground=c["hinweis"])
        self.master.configure(background=c["bg"])
        for opt, farbe in (("background", c["feld"]), ("foreground", c["fg"]),
                           ("selectBackground", c["auswahl"]),
                           ("selectForeground", c["auswahl_fg"])):
            self.master.option_add(f"*TCombobox*Listbox.{opt}", farbe)
        for w in self._alle_widgets(self.master):
            if isinstance(w, ttk.Combobox):
                try:  # Auswahlliste, falls schon erzeugt, ebenfalls umfärben
                    lb = str(self.tk.call("ttk::combobox::PopdownWindow", str(w))) + ".f.l"
                    self.tk.call(lb, "configure", "-background", c["feld"],
                                 "-foreground", c["fg"],
                                 "-selectbackground", c["auswahl"],
                                 "-selectforeground", c["auswahl_fg"])
                except tk.TclError:
                    pass
        for t in self._text_widgets:
            t.configure(background=c["feld"], foreground=c["fg"],
                        insertbackground=c["fg"], selectbackground=c["auswahl"],
                        selectforeground=c["auswahl_fg"], font=(fam, n),
                        highlightbackground=c["rand"], highlightcolor=c["auswahl"])
            t.tag_configure("titel", font=(fam, n + 1, "bold"))
            t.tag_configure("zahl", font=(fam, n + 2, "bold"), foreground=c["zahl"])
            t.tag_configure("hinweis", foreground=c["hinweis"])
        if speichern:
            self.einstellungen_sichern(meldung=False)

    # ---------------- Liste prüfen ----------------
    def _tab_liste(self):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text="Liste prüfen")
        ttk.Label(f, text="Ein Wort oder Name pro Zeile (auch durch ; oder , getrennt):"
                  ).pack(anchor="w")
        self.l_eingabe = tk.Text(f, height=7, wrap="word", padx=6, pady=6)
        self.l_eingabe.pack(fill="x", pady=(4, 0))
        zeile = ttk.Frame(f)
        zeile.pack(fill="x", pady=6)
        self.l_ziel = tk.StringVar()
        ttk.Button(zeile, text="Prüfen", command=self.liste_pruefen).pack(side="left")
        ttk.Button(zeile, text="Datei laden …", command=self.liste_datei).pack(
            side="left", padx=6)
        ttk.Label(zeile, text="Zielsumme (optional):").pack(side="left", padx=(12, 0))
        ttk.Entry(zeile, textvariable=self.l_ziel, width=8).pack(side="left", padx=6)
        self.l_status = ttk.Label(zeile, text="")
        self.l_status.pack(side="left", padx=12)
        spalten = [("Eintrag", 220, "w", "text"), ("Summe", 70, "center", "int"),
                   ("Abw. vom Ziel", 125, "center", "abw"),
                   ("Primzahl?", 80, "center", "text"),
                   ("Primfaktoren", 200, "w", "text"), ("Quersumme", 90, "center", "int")]
        self.l_liste = self._neue_liste(f, spalten)
        self.l_liste.pack(fill="both", expand=True)

    @staticmethod
    def _eintraege_aus_text(text):
        gesehen, erg = set(), []
        for t in re.split(r"[\n;,\t]+", text):
            t = t.strip()
            if t and t.casefold() not in gesehen:
                gesehen.add(t.casefold())
                erg.append(t)
        return erg

    def liste_datei(self):
        pfad = filedialog.askopenfilename(
            title="Liste wählen (eine Zeile pro Eintrag)",
            filetypes=[("Textdateien", "*.txt *.csv"), ("Alle Dateien", "*.*")])
        if not pfad:
            return
        try:
            eintraege = lade_liste(pfad)
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror("Fehler", f"Datei konnte nicht gelesen werden:\n{e}")
            return
        self.l_eingabe.delete("1.0", "end")
        self.l_eingabe.insert("1.0", "\n".join(eintraege))
        self.l_status.configure(text=f"{len(eintraege)} Einträge geladen")

    def liste_pruefen(self):
        eintraege = self._eintraege_aus_text(self.l_eingabe.get("1.0", "end"))
        ziel = None
        if self.l_ziel.get().strip():
            try:
                ziel = int(self.l_ziel.get())
            except ValueError:
                messagebox.showwarning("Eingabe", "Die Zielsumme muss eine ganze Zahl sein.")
                return
        zeilen, leer = [], 0
        for e in eintraege:
            s = wert(e, self.ae())
            if s == 0:
                leer += 1
                continue
            zeilen.append((e, s, None if ziel is None else s - ziel,
                           "ja" if ist_prim(s) else "nein", faktoren_text(s),
                           quersumme(s)))
        self.l_liste.setze(zeilen)
        text = f"{len(zeilen)} Einträge berechnet"
        if leer:
            text += f", {leer} ohne Buchstaben übersprungen"
        self.l_status.configure(text=text)

    # ---------------- Favoriten ----------------
    def _tab_favoriten(self):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text="Favoriten")
        self._fav_tab = f
        ttk.Label(f, text="Mit ★ markierte Einträge (Doppelklick in einer Ergebnistabelle "
                          "oder Button „★ Favorit an/aus“). Gespeichert in "
                          "~/.primosophie_favoriten.json.",
                  style="Hinweis.TLabel", wraplength=860).pack(anchor="w", pady=(0, 6))
        spalten = [("Name", 240, "w", "text"), ("Summe", 80, "center", "int"),
                   ("Primfaktoren", 180, "w", "text"), ("Bedeutung", 280, "w", "text")]
        self.fav_liste = self._neue_liste(f, spalten, info_spalte=3, fav_spalte=False,
                                          fav_knopf="Aus Favoriten entfernen")
        self.fav_liste.pack(fill="both", expand=True)

    # ---------------- Tab 4: Vergleich ----------------
    def _tab_vergleich(self):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text="Vergleich")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        zeile.columnconfigure(1, weight=1)
        zeile.columnconfigure(3, weight=1)
        self.v_a = tk.StringVar()
        self.v_b = tk.StringVar()
        ttk.Label(zeile, text="Wort A:").grid(row=0, column=0)
        ttk.Entry(zeile, textvariable=self.v_a).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Label(zeile, text="Wort B:").grid(row=0, column=2)
        eb = ttk.Entry(zeile, textvariable=self.v_b)
        eb.grid(row=0, column=3, sticky="ew", padx=6)
        eb.bind("<Return>", lambda _ev: self.vergleichen())
        ttk.Button(zeile, text="Vergleichen", command=self.vergleichen).grid(row=0, column=4)
        self.v_aus = self._text_widget(f)
        self.v_aus.pack(fill="both", expand=True, pady=(8, 0))

    def vergleichen(self):
        a, b = self.v_a.get().strip(), self.v_b.get().strip()
        self._leeren(self.v_aus)
        if not normalisieren(a, self.ae()) or not normalisieren(b, self.ae()):
            messagebox.showinfo("Eingabe", "Bitte zwei Wörter eingeben.")
            return
        sa, sb = wert(a, self.ae()), wert(b, self.ae())
        t = self.v_aus
        self._schreibe(t, f"{a} = ", "titel")
        self._schreibe(t, f"{sa}", "zahl")
        self._schreibe(t, f"   ({faktoren_text(sa)})\n")
        self._schreibe(t, f"{b} = ", "titel")
        self._schreibe(t, f"{sb}", "zahl")
        self._schreibe(t, f"   ({faktoren_text(sb)})\n\n")
        if sa == sb:
            self._schreibe(t, "Gleicher Wert: die Wörter sind primosophisch äquivalent.\n", "titel")
        else:
            self._schreibe(t, f"Differenz: {abs(sa - sb)}, Summe: {sa + sb}\n")
        g = gcd(sa, sb)
        if g > 1:
            self._schreibe(t, f"Größter gemeinsamer Teiler: {g} ({faktoren_text(g)})\n")
        else:
            self._schreibe(t, "Keine gemeinsamen Primfaktoren.\n", "hinweis")
        gem = sorted({p for p, _ in faktorisieren(sa)} & {p for p, _ in faktorisieren(sb)})
        if gem:
            self._schreibe(t, "Gemeinsame Primfaktoren: " + ", ".join(map(str, gem)) + "\n")


def main():
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
