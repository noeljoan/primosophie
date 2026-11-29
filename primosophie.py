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
  * Oberfläche in Deutsch, English, Français und Español (Auswahl im Fenster)

Start:  python primosophie.py
"""

import csv
import json
import os
import queue
import re
import socket
import sys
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
    "p": WERTE,                                    # Primosophie
    "e": list(range(1, 27)),                       # Einfach A=1 … Z=26
    "y": [(i % 9) + 1 for i in range(26)],         # Pythagoreisch 1–9
}
SYSTEM_STANDARD = "p"
# Frühere Versionen speicherten den deutschen Anzeigenamen in den Einstellungen.
_ALTE_SYSTEMNAMEN = {"Primosophie (A=1, dann Primzahlen)": "p",
                     "Einfach (A=1 … Z=26)": "e",
                     "Pythagoreisch (1–9, wiederholt)": "y"}
_system = SYSTEM_STANDARD


def setze_system(name):
    """Buchstabenwerte umstellen; unbekannte Namen ergeben das Standardsystem."""
    global _system
    name = _ALTE_SYSTEMNAMEN.get(name, name)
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
brother sister friend enemy devil angel paradise hell eternity infinity
amor sabiduría dios luz verdad paz esperanza fe libertad belleza vida muerte
alma espíritu corazón cielo tierra agua fuego aire sol luna estrella tiempo
espacio azar destino gracia valor fuerza razón conciencia alegría tristeza
miedo odio orgullo felicidad milagro sueño voluntad naturaleza hombre niño
madre padre hermano hermana amigo enemigo diablo ángel paraíso infierno
eternidad""".split()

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
Carmen Rosa Lucía Sofía Valeria Camila Isabel Gabriela Daniela
Alba Beatriz Dolores Esperanza Guadalupe Jimena Lourdes Mercedes Pilar
Rocío Teresa Marta Ana Sara""".split()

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
Mateo Javier Carlos Miguel Pablo Sergio Fernando Rafael Andrés
Álvaro Bernardo Cristóbal Emilio Federico Gonzalo Hernán Ignacio Joaquín
Leonardo Nicolás Óscar Ramón Salvador Tomás""".split()

# --------------------------------------------------------------------------
# Sprachen: Deutsch, English, Français, Español (Platzhalter {0}, {1} … in tr())
# --------------------------------------------------------------------------
SPRACHEN = ["de", "en", "fr", "es"]
SPRACHNAMEN = {"de": "Deutsch", "en": "English", "fr": "Français", "es": "Español"}

L = {
"de": {
    "settings": "Einstellungen",
    "ae": "Umlaute auflösen (ä → ae, ö → oe, ü → ue); sonst ä → a usw.",
    "wl_load": "Wortliste laden …", "wl_n": "{0} Wörter eingebaut",
    "wl_n2": "Wörter: {0} eingebaut + {1} eigene", "alpha": "Alphabet anzeigen",
    "alpha_t": "Buchstabenwerte – {0}", "lv": "Buchstabenwerte:", "dark": "Dunkelmodus",
    "font": "Schrift:", "lang": "Sprache:",
    "sys_p": "Primosophie (A=1, dann Primzahlen)", "sys_e": "Einfach (A=1 … Z=26)",
    "sys_y": "Pythagoreisch (1–9, wiederholt)",
    "tab0": "Wort berechnen", "tab1": "Zahl → Wörter", "tab2": "Namen vorschlagen",
    "tab3": "Liste prüfen", "tab4": "Vergleich", "tab5": "Favoriten",
    "dlg_wl": "Wortliste wählen (eine Zeile pro Wort)",
    "dlg_nl": "Namensliste wählen (eine Zeile pro Name)",
    "dlg_li": "Liste wählen (eine Zeile pro Eintrag)",
    "ft_txt": "Textdateien", "ft_all": "Alle Dateien", "dlg_save": "Ergebnisse speichern",
    "ft_csv": "CSV (Excel, Semikolon)", "ft_txtf": "Textdatei",
    "t_err": "Fehler", "t_input": "Eingabe", "t_fav": "Favoriten", "t_export": "Export",
    "t_save": "Speichern", "t_key": "API-Schlüssel", "t_access": "KI-Zugang",
    "t_models": "Modelle laden", "t_ai": "KI-Suche", "t_hist": "Verlauf",
    "e_read": "Datei konnte nicht gelesen werden:\n{0}",
    "e_write": "Datei konnte nicht geschrieben werden:\n{0}",
    "e_ints": "Bitte ganze Zahlen eingeben.",
    "filter": "Filter:", "fav_toggle": "★ Favorit an/aus", "fav_remove": "Aus Favoriten entfernen",
    "copy": "Kopieren", "export": "Exportieren …", "cnt": "Einträge: {0}", "cnt_f": "{0} von {1}",
    "copied": "Zeilen kopiert: {0}", "exported": "Zeilen exportiert: {0}",
    "fav_none": "Bitte zuerst einen oder mehrere Einträge markieren (oder Doppelklick auf einen Eintrag).",
    "exp_none": "Keine Ergebnisse zum Exportieren.",
    "c_name": "Name", "c_entry": "Eintrag", "c_sum": "Summe", "c_dev": "Abweichung",
    "c_mean": "Bedeutung", "c_devt": "Abw. vom Ziel", "c_isp": "Primzahl?",
    "c_fac": "Primfaktoren", "c_qs": "Quersumme", "yes": "ja", "no": "nein",
    "w_lbl": "Wort / Name:", "calc": "Berechnen", "w_enter": "Bitte ein Wort oder einen Namen eingeben.",
    "w_val": "Primosophischer Wert: ", "prime_l": "Primzahl", "notprime_l": "keine Primzahl",
    "w_single": "Einzelne Wörter: ", "w_same": "Wörter mit gleichem Wert: ",
    "w_nolist": "keine in der Liste (Wortliste laden für mehr)",
    "z_lbl": "Zahl:", "tol": "Toleranz ±", "findw": "Wörter suchen",
    "z_info": "{0}: {1}; Primfaktoren {2}; Quersumme {3}",
    "z_none": "  –  keine Wörter gefunden (Toleranz erhöhen oder Wortliste laden)",
    "crit": "Wunschkriterien", "target": "Zielsumme:", "sumfor": "Summe gilt für:",
    "m_first": "Nur Vorname", "m_full": "Vorname + Nachname", "surname": "Nachname:",
    "startsw": "Beginnt mit:", "gender": "Geschlecht:", "gall": "alle", "gf": "weiblich",
    "gm": "männlich", "own_names": "Eigene Namensliste …",
    "aih": "KI-Vorschläge", "wish": "Wunsch:",
    "wishph": "z. B. französische Mädchennamen mit der Bedeutung Stärke",
    "prov": "Anbieter:", "model": "Modell:", "loadm": "Modelle laden", "key": "API-Schlüssel:",
    "rounds": "Runden:", "aigo": "Mit KI suchen", "savekey": "Schlüssel speichern ({0})",
    "where_kc": "im Schlüsselbund des Systems", "where_file": "unverschlüsselt in ~/.primosophie.json",
    "cancel": "Abbrechen", "extra": "Zusatz:", "history": "Verlauf …",
    "auto": "Bei Fehlern anderes Modell versuchen (OpenRouter/Ollama)",
    "cache": "Frühere Vorschläge wiederverwenden (Cache)", "fromlist": "Aus Liste suchen",
    "prov_ollama": "Ollama (lokal)",
    "cost_local": "Lokal: keine Kosten, die Dauer hängt von deinem Rechner ab.",
    "cost_free": "Kostenlose Modelle (:free), bis zu {0} Anfragen; Limits pro Minute/Tag sind möglich.",
    "cost_paid": "Bezahlter Anbieter: bis zu {0} Anfragen (eine pro Runde), die Kosten trägt dein Konto.",
    "n_loaded": "Eigene Namen geladen: {0}", "hitsfor": "Treffer für {1}: {0}",
    "kai_search": "KI sucht ({0}, {1}) …{2}",
    "kai_tip": " (Tipp: „{0}“ liefert Ersatzmodelle für Fehlerfälle)",
    "kai_prog": "Runde {0}/{1}: Treffer bisher: {2}", "kai_wait": "Runde {0}/{1}: warte auf die KI …",
    "kai_done": "KI-Treffer: {0} (Summen vom Programm geprüft)",
    "kai_none": "Keine Treffer – mehr Runden oder Toleranz versuchen",
    "kai_abort": "Abgebrochen – Treffer aus den fertigen Runden: {0}",
    "kai_cache": "Cache: {0} frühere Vorschläge geprüft, {1} Treffer",
    "kai_small": "Die Zielsumme ist kleiner als der Wert des Nachnamens.",
    "kai_need": "Bitte API-Schlüssel und Modell für {0} angeben. Optional lässt er sich über das Häkchen speichern; alternativ die Umgebungsvariable {1} setzen.",
    "key_first": "Bitte zuerst den Schlüssel für {0} eintragen.",
    "loadingm": "Lade Modellliste …", "nomodels": "Keine Modelle gefunden",
    "nmodels": "Modelle von {1} geladen: {0}",
    "sys_changed": "Buchstabenwerte geändert – bitte neu suchen",
    "save_err": "Einstellungen konnten nicht nach {0} geschrieben werden.",
    "h_title": "Suchverlauf", "h_time": "Zeit", "h_wish": "Wunsch", "h_goal": "Ziel",
    "h_prov": "Anbieter · Modell", "h_hits": "Treffer", "h_nowish": "(kein Wunsch)",
    "h_apply": "Übernehmen", "h_again": "Erneut suchen", "h_clear": "Verlauf leeren",
    "h_close": "Schließen", "h_clearq": "Den gesamten Verlauf löschen?",
    "l_hint": "Ein Wort oder Name pro Zeile (auch durch ; oder , getrennt):",
    "check": "Prüfen", "l_file": "Datei laden …", "target_opt": "Zielsumme (optional):",
    "l_loaded": "Einträge geladen: {0}", "l_badtarget": "Die Zielsumme muss eine ganze Zahl sein.",
    "listdone": "Berechnete Einträge: {0}", "listskip": ", ohne Buchstaben übersprungen: {0}",
    "fav_hint": "Mit ★ markierte Einträge (Doppelklick in einer Ergebnistabelle oder Button „{0}“). Gespeichert in ~/.primosophie_favoriten.json.",
    "worda": "Wort A:", "wordb": "Wort B:", "cmp": "Vergleichen", "twowords": "Bitte zwei Wörter eingeben.",
    "equal": "Gleicher Wert: die Wörter sind primosophisch äquivalent.",
    "diffsum": "Differenz: {0}, Summe: {1}", "gcd": "Größter gemeinsamer Teiler: {0} ({1})",
    "nogcd": "Keine gemeinsamen Primfaktoren.", "commonf": "Gemeinsame Primfaktoren: {0}",
    "e_api": "API-Fehler {0}: {1}", "e_to1": "Zeitüberschreitung bei der Verbindung zur API",
    "e_noconn": "Keine Verbindung zur API: {0}",
    "e_to2": "Zeitüberschreitung: die API hat nicht rechtzeitig geantwortet",
    "e_net": "Netzwerk- oder Antwortfehler: {0}", "e_chat": "API-Fehler: {0}",
    "e_empty": "Die API lieferte keine Antwort (leere Auswahl)", "e_nomodel": "Kein Modell erreichbar",
    "mk_switch": "{0} nicht nutzbar ({1}) – wechsle zu {2} …",
    "mk_nolist": "{0} lieferte keine brauchbare Liste – wechsle zu {1} …",
    "ksys": "Du hilfst bei der Namenssuche für eine Primosophie-Anwendung. Antworte ausschließlich mit einem gültigen JSON-Array, ohne Text davor oder danach.",
    "p1": "Jeder Buchstabe hat einen festen Zahlenwert ({0}): {1}.",
    "p2": "Der Wert eines Namens ist die Summe seiner Buchstabenwerte.",
    "p3": "Gesucht werden Vornamen. Wunsch: {0}.", "p3none": "keine besonderen Vorgaben",
    "p4": "Der Nachname „{0}“ hat den Wert {1}. Die Gesamtsumme soll {2}{3} sein, der Vorname allein also {4}{3}.",
    "p4b": "Der Vorname soll den Wert {0}{1} haben.", "ptol": " (Toleranz ±{0})",
    "p5": "Der Name soll mit „{0}“ beginnen.",
    "p6": "Bisherige Versuche mit der vom Programm exakt berechneten Vornamenssumme (nicht wiederholen, aber daraus lernen: ähnliche Namen mit einem Buchstaben mehr oder weniger können die Zielsumme treffen):",
    "p7": "Zusätzliche Vorgabe des Nutzers: {0}",
    "p8": 'Nenne {0} neue, real existierende Vornamen als JSON-Array: [{"name": "...", "bedeutung": "sehr kurz"}]. Rechne die Summe möglichst selbst nach; das Programm prüft sie noch einmal.',
},
"en": {
    "settings": "Settings",
    "ae": "Expand umlauts (ä → ae, ö → oe, ü → ue); else ä → a",
    "wl_load": "Load word list …", "wl_n": "Built-in words: {0}",
    "wl_n2": "Words: {0} built-in + {1} custom", "alpha": "Show alphabet",
    "alpha_t": "Letter values – {0}", "lv": "Letter values:", "dark": "Dark mode",
    "font": "Font size:", "lang": "Language:",
    "sys_p": "Primosophie (A=1, then primes)", "sys_e": "Simple (A=1 … Z=26)",
    "sys_y": "Pythagorean (1–9, repeating)",
    "tab0": "Calculate word", "tab1": "Number → words", "tab2": "Suggest names",
    "tab3": "Check list", "tab4": "Compare", "tab5": "Favorites",
    "dlg_wl": "Choose word list (one word per line)",
    "dlg_nl": "Choose name list (one name per line)",
    "dlg_li": "Choose list (one entry per line)",
    "ft_txt": "Text files", "ft_all": "All files", "dlg_save": "Save results",
    "ft_csv": "CSV (Excel, semicolon)", "ft_txtf": "Text file",
    "t_err": "Error", "t_input": "Input", "t_fav": "Favorites", "t_export": "Export",
    "t_save": "Save", "t_key": "API key", "t_access": "AI access",
    "t_models": "Load models", "t_ai": "AI search", "t_hist": "History",
    "e_read": "The file could not be read:\n{0}",
    "e_write": "The file could not be written:\n{0}",
    "e_ints": "Please enter whole numbers.",
    "filter": "Filter:", "fav_toggle": "★ Toggle favorite", "fav_remove": "Remove from favorites",
    "copy": "Copy", "export": "Export …", "cnt": "Entries: {0}", "cnt_f": "{0} of {1}",
    "copied": "Rows copied: {0}", "exported": "Rows exported: {0}",
    "fav_none": "Please select one or more entries first (or double-click an entry).",
    "exp_none": "No results to export.",
    "c_name": "Name", "c_entry": "Entry", "c_sum": "Sum", "c_dev": "Deviation",
    "c_mean": "Meaning", "c_devt": "Dev. from target", "c_isp": "Prime?",
    "c_fac": "Prime factors", "c_qs": "Digit sum", "yes": "yes", "no": "no",
    "w_lbl": "Word / name:", "calc": "Calculate", "w_enter": "Please enter a word or a name.",
    "w_val": "Primosophic value: ", "prime_l": "prime number", "notprime_l": "not a prime number",
    "w_single": "Individual words: ", "w_same": "Words with the same value: ",
    "w_nolist": "none in the list (load a word list for more)",
    "z_lbl": "Number:", "tol": "Tolerance ±", "findw": "Find words",
    "z_info": "{0}: {1}; prime factors {2}; digit sum {3}",
    "z_none": "  –  no words found (increase the tolerance or load a word list)",
    "crit": "Criteria", "target": "Target sum:", "sumfor": "Sum applies to:",
    "m_first": "First name only", "m_full": "First name + surname", "surname": "Surname:",
    "startsw": "Starts with:", "gender": "Gender:", "gall": "all", "gf": "female",
    "gm": "male", "own_names": "Own name list …",
    "aih": "AI suggestions", "wish": "Wish:",
    "wishph": "e.g. French girls' names meaning strength",
    "prov": "Provider:", "model": "Model:", "loadm": "Load models", "key": "API key:",
    "rounds": "Rounds:", "aigo": "Search with AI", "savekey": "Save key ({0})",
    "where_kc": "in the system keychain", "where_file": "unencrypted in ~/.primosophie.json",
    "cancel": "Cancel", "extra": "Extra:", "history": "History …",
    "auto": "Try another model on errors (OpenRouter/Ollama)",
    "cache": "Reuse earlier suggestions (cache)", "fromlist": "Search in list",
    "prov_ollama": "Ollama (local)",
    "cost_local": "Local: no cost, the duration depends on your computer.",
    "cost_free": "Free models (:free), up to {0} requests; limits per minute/day are possible.",
    "cost_paid": "Paid provider: up to {0} requests (one per round), billed to your account.",
    "n_loaded": "Own names loaded: {0}", "hitsfor": "Matches for {1}: {0}",
    "kai_search": "AI is searching ({0}, {1}) …{2}",
    "kai_tip": " (Tip: “{0}” provides fallback models for error cases)",
    "kai_prog": "Round {0}/{1}: matches so far: {2}", "kai_wait": "Round {0}/{1}: waiting for the AI …",
    "kai_done": "AI matches: {0} (sums verified by the program)",
    "kai_none": "No matches – try more rounds or some tolerance",
    "kai_abort": "Cancelled – matches from the completed rounds: {0}",
    "kai_cache": "Cache: {0} earlier suggestions checked, {1} matches",
    "kai_small": "The target sum is smaller than the value of the surname.",
    "kai_need": "Please enter an API key and a model for {0}. You can store the key with the checkbox; alternatively set the environment variable {1}.",
    "key_first": "Please enter the key for {0} first.",
    "loadingm": "Loading model list …", "nomodels": "No models found",
    "nmodels": "Models loaded from {1}: {0}",
    "sys_changed": "Letter values changed – please search again",
    "save_err": "The settings could not be written to {0}.",
    "h_title": "Search history", "h_time": "Time", "h_wish": "Wish", "h_goal": "Target",
    "h_prov": "Provider · model", "h_hits": "Matches", "h_nowish": "(no wish)",
    "h_apply": "Apply", "h_again": "Search again", "h_clear": "Clear history",
    "h_close": "Close", "h_clearq": "Delete the entire history?",
    "l_hint": "One word or name per line (also separated by ; or ,):",
    "check": "Check", "l_file": "Load file …", "target_opt": "Target sum (optional):",
    "l_loaded": "Entries loaded: {0}", "l_badtarget": "The target sum must be a whole number.",
    "listdone": "Entries calculated: {0}", "listskip": ", skipped (no letters): {0}",
    "fav_hint": "Entries marked with ★ (double-click in a result table or the “{0}” button). Saved in ~/.primosophie_favoriten.json.",
    "worda": "Word A:", "wordb": "Word B:", "cmp": "Compare", "twowords": "Please enter two words.",
    "equal": "Same value: the words are primosophically equivalent.",
    "diffsum": "Difference: {0}, sum: {1}", "gcd": "Greatest common divisor: {0} ({1})",
    "nogcd": "No common prime factors.", "commonf": "Common prime factors: {0}",
    "e_api": "API error {0}: {1}", "e_to1": "Timeout while connecting to the API",
    "e_noconn": "No connection to the API: {0}",
    "e_to2": "Timeout: the API did not respond in time",
    "e_net": "Network or response error: {0}", "e_chat": "API error: {0}",
    "e_empty": "The API returned no answer (empty choices)", "e_nomodel": "No model reachable",
    "mk_switch": "{0} unusable ({1}) – switching to {2} …",
    "mk_nolist": "{0} returned no usable list – switching to {1} …",
    "ksys": "You help with the name search for a Primosophie application. Reply only with a valid JSON array, with no text before or after it.",
    "p1": "Every letter has a fixed numeric value ({0}): {1}.",
    "p2": "The value of a name is the sum of its letter values.",
    "p3": "We are looking for first names. Wish: {0}.", "p3none": "no particular requirements",
    "p4": "The surname “{0}” has the value {1}. The total sum should be {2}{3}, so the first name alone should be {4}{3}.",
    "p4b": "The first name should have the value {0}{1}.", "ptol": " (tolerance ±{0})",
    "p5": "The name should start with “{0}”.",
    "p6": "Previous attempts with the first-name sum calculated exactly by the program (do not repeat them, but learn from them: similar names with one letter more or fewer may hit the target sum):",
    "p7": "Additional requirement from the user: {0}",
    "p8": 'Name {0} new, real first names as a JSON array: [{"name": "...", "meaning": "very short"}]. Calculate the sum yourself if possible; the program will verify it again.',
},
"fr": {
    "settings": "Paramètres",
    "ae": "Résoudre les trémas (ä → ae, ö → oe, ü → ue) ; sinon ä → a",
    "wl_load": "Charger une liste de mots …", "wl_n": "Mots intégrés : {0}",
    "wl_n2": "Mots : {0} intégrés + {1} perso", "alpha": "Afficher l'alphabet",
    "alpha_t": "Valeurs des lettres – {0}", "lv": "Valeurs des lettres :", "dark": "Mode sombre",
    "font": "Police :", "lang": "Langue :",
    "sys_p": "Primosophie (A=1, puis nombres premiers)", "sys_e": "Simple (A=1 … Z=26)",
    "sys_y": "Pythagoricien (1–9, répété)",
    "tab0": "Calculer un mot", "tab1": "Nombre → mots", "tab2": "Suggérer des prénoms",
    "tab3": "Vérifier une liste", "tab4": "Comparer", "tab5": "Favoris",
    "dlg_wl": "Choisir une liste de mots (un mot par ligne)",
    "dlg_nl": "Choisir une liste de prénoms (un prénom par ligne)",
    "dlg_li": "Choisir une liste (une entrée par ligne)",
    "ft_txt": "Fichiers texte", "ft_all": "Tous les fichiers", "dlg_save": "Enregistrer les résultats",
    "ft_csv": "CSV (Excel, point-virgule)", "ft_txtf": "Fichier texte",
    "t_err": "Erreur", "t_input": "Saisie", "t_fav": "Favoris", "t_export": "Export",
    "t_save": "Enregistrement", "t_key": "Clé API", "t_access": "Accès IA",
    "t_models": "Charger les modèles", "t_ai": "Recherche IA", "t_hist": "Historique",
    "e_read": "Impossible de lire le fichier :\n{0}",
    "e_write": "Impossible d'écrire le fichier :\n{0}",
    "e_ints": "Veuillez saisir des nombres entiers.",
    "filter": "Filtre :", "fav_toggle": "★ Favori oui/non", "fav_remove": "Retirer des favoris",
    "copy": "Copier", "export": "Exporter …", "cnt": "Entrées : {0}", "cnt_f": "{0} sur {1}",
    "copied": "Lignes copiées : {0}", "exported": "Lignes exportées : {0}",
    "fav_none": "Veuillez d'abord sélectionner une ou plusieurs entrées (ou double-cliquer sur une entrée).",
    "exp_none": "Aucun résultat à exporter.",
    "c_name": "Nom", "c_entry": "Entrée", "c_sum": "Somme", "c_dev": "Écart",
    "c_mean": "Signification", "c_devt": "Écart / cible", "c_isp": "Premier ?",
    "c_fac": "Facteurs premiers", "c_qs": "Somme des chiffres", "yes": "oui", "no": "non",
    "w_lbl": "Mot / nom :", "calc": "Calculer", "w_enter": "Veuillez saisir un mot ou un nom.",
    "w_val": "Valeur primosophique : ", "prime_l": "nombre premier", "notprime_l": "pas un nombre premier",
    "w_single": "Mots individuels : ", "w_same": "Mots de même valeur : ",
    "w_nolist": "aucun dans la liste (chargez une liste de mots pour en avoir plus)",
    "z_lbl": "Nombre :", "tol": "Tolérance ±", "findw": "Chercher des mots",
    "z_info": "{0} : {1} ; facteurs premiers {2} ; somme des chiffres {3}",
    "z_none": "  –  aucun mot trouvé (augmentez la tolérance ou chargez une liste de mots)",
    "crit": "Critères", "target": "Somme cible :", "sumfor": "La somme vaut pour :",
    "m_first": "Prénom seul", "m_full": "Prénom + nom de famille", "surname": "Nom de famille :",
    "startsw": "Commence par :", "gender": "Genre :", "gall": "tous", "gf": "féminin",
    "gm": "masculin", "own_names": "Liste de prénoms perso …",
    "aih": "Suggestions de l'IA", "wish": "Souhait :",
    "wishph": "p. ex. prénoms féminins français signifiant la force",
    "prov": "Fournisseur :", "model": "Modèle :", "loadm": "Charger les modèles", "key": "Clé API :",
    "rounds": "Tours :", "aigo": "Chercher avec l'IA", "savekey": "Enregistrer la clé ({0})",
    "where_kc": "dans le trousseau du système", "where_file": "en clair dans ~/.primosophie.json",
    "cancel": "Annuler", "extra": "Complément :", "history": "Historique …",
    "auto": "Essayer un autre modèle en cas d'erreur (OpenRouter/Ollama)",
    "cache": "Réutiliser les propositions précédentes (cache)", "fromlist": "Chercher dans la liste",
    "prov_ollama": "Ollama (local)",
    "cost_local": "Local : aucun coût, la durée dépend de votre ordinateur.",
    "cost_free": "Modèles gratuits (:free), jusqu'à {0} requêtes ; des limites par minute/jour sont possibles.",
    "cost_paid": "Fournisseur payant : jusqu'à {0} requêtes (une par tour), facturées sur votre compte.",
    "n_loaded": "Prénoms perso chargés : {0}", "hitsfor": "Résultats pour {1} : {0}",
    "kai_search": "L'IA cherche ({0}, {1}) …{2}",
    "kai_tip": " (Astuce : « {0} » fournit des modèles de remplacement en cas d'erreur)",
    "kai_prog": "Tour {0}/{1} : résultats jusqu'ici : {2}", "kai_wait": "Tour {0}/{1} : attente de l'IA …",
    "kai_done": "Résultats de l'IA : {0} (sommes vérifiées par le programme)",
    "kai_none": "Aucun résultat – essayez plus de tours ou un peu de tolérance",
    "kai_abort": "Annulé – résultats des tours terminés : {0}",
    "kai_cache": "Cache : {0} propositions précédentes vérifiées, {1} résultats",
    "kai_small": "La somme cible est inférieure à la valeur du nom de famille.",
    "kai_need": "Veuillez indiquer une clé API et un modèle pour {0}. La clé peut être enregistrée avec la case à cocher ; sinon, définissez la variable d'environnement {1}.",
    "key_first": "Veuillez d'abord saisir la clé pour {0}.",
    "loadingm": "Chargement de la liste des modèles …", "nomodels": "Aucun modèle trouvé",
    "nmodels": "Modèles chargés depuis {1} : {0}",
    "sys_changed": "Valeurs des lettres modifiées – veuillez relancer la recherche",
    "save_err": "Impossible d'écrire les paramètres dans {0}.",
    "h_title": "Historique des recherches", "h_time": "Heure", "h_wish": "Souhait", "h_goal": "Cible",
    "h_prov": "Fournisseur · modèle", "h_hits": "Résultats", "h_nowish": "(aucun souhait)",
    "h_apply": "Reprendre", "h_again": "Relancer", "h_clear": "Vider l'historique",
    "h_close": "Fermer", "h_clearq": "Supprimer tout l'historique ?",
    "l_hint": "Un mot ou nom par ligne (aussi séparés par ; ou ,) :",
    "check": "Vérifier", "l_file": "Charger un fichier …", "target_opt": "Somme cible (facultatif) :",
    "l_loaded": "Entrées chargées : {0}", "l_badtarget": "La somme cible doit être un nombre entier.",
    "listdone": "Entrées calculées : {0}", "listskip": ", ignorées (sans lettres) : {0}",
    "fav_hint": "Entrées marquées d'une ★ (double-clic dans un tableau de résultats ou bouton « {0} »). Enregistrées dans ~/.primosophie_favoriten.json.",
    "worda": "Mot A :", "wordb": "Mot B :", "cmp": "Comparer", "twowords": "Veuillez saisir deux mots.",
    "equal": "Même valeur : les mots sont primosophiquement équivalents.",
    "diffsum": "Différence : {0}, somme : {1}", "gcd": "Plus grand commun diviseur : {0} ({1})",
    "nogcd": "Aucun facteur premier commun.", "commonf": "Facteurs premiers communs : {0}",
    "e_api": "Erreur API {0} : {1}", "e_to1": "Délai dépassé lors de la connexion à l'API",
    "e_noconn": "Pas de connexion à l'API : {0}",
    "e_to2": "Délai dépassé : l'API n'a pas répondu à temps",
    "e_net": "Erreur réseau ou de réponse : {0}", "e_chat": "Erreur API : {0}",
    "e_empty": "L'API n'a pas fourni de réponse (choix vide)", "e_nomodel": "Aucun modèle joignable",
    "mk_switch": "{0} inutilisable ({1}) – passage à {2} …",
    "mk_nolist": "{0} n'a pas fourni de liste exploitable – passage à {1} …",
    "ksys": "Tu aides à la recherche de prénoms pour une application Primosophie. Réponds uniquement par un tableau JSON valide, sans texte avant ni après.",
    "p1": "Chaque lettre a une valeur numérique fixe ({0}) : {1}.",
    "p2": "La valeur d'un nom est la somme des valeurs de ses lettres.",
    "p3": "On cherche des prénoms. Souhait : {0}.", "p3none": "aucune exigence particulière",
    "p4": "Le nom de famille « {0} » a la valeur {1}. La somme totale doit être {2}{3}, donc le prénom seul {4}{3}.",
    "p4b": "Le prénom doit avoir la valeur {0}{1}.", "ptol": " (tolérance ±{0})",
    "p5": "Le nom doit commencer par « {0} ».",
    "p6": "Essais précédents avec la somme du prénom calculée exactement par le programme (ne pas les répéter, mais en tirer des enseignements : des prénoms proches avec une lettre de plus ou de moins peuvent atteindre la somme cible) :",
    "p7": "Exigence supplémentaire de l'utilisateur : {0}",
    "p8": 'Donne {0} nouveaux prénoms réellement existants sous forme de tableau JSON : [{"name": "...", "signification": "très courte"}]. Calcule toi-même la somme si possible ; le programme la vérifiera encore.',
},
"es": {
    "settings": "Ajustes",
    "ae": "Descomponer diéresis (ä → ae, ö → oe, ü → ue); si no, ä → a",
    "wl_load": "Cargar lista de palabras …", "wl_n": "Palabras integradas: {0}",
    "wl_n2": "Palabras: {0} integradas + {1} propias", "alpha": "Mostrar alfabeto",
    "alpha_t": "Valores de las letras – {0}", "lv": "Valores de las letras:", "dark": "Modo oscuro",
    "font": "Fuente:", "lang": "Idioma:",
    "sys_p": "Primosophie (A=1, luego números primos)", "sys_e": "Simple (A=1 … Z=26)",
    "sys_y": "Pitagórico (1–9, repetido)",
    "tab0": "Calcular palabra", "tab1": "Número → palabras", "tab2": "Sugerir nombres",
    "tab3": "Revisar lista", "tab4": "Comparar", "tab5": "Favoritos",
    "dlg_wl": "Elegir lista de palabras (una palabra por línea)",
    "dlg_nl": "Elegir lista de nombres (un nombre por línea)",
    "dlg_li": "Elegir lista (una entrada por línea)",
    "ft_txt": "Archivos de texto", "ft_all": "Todos los archivos", "dlg_save": "Guardar resultados",
    "ft_csv": "CSV (Excel, punto y coma)", "ft_txtf": "Archivo de texto",
    "t_err": "Error", "t_input": "Entrada", "t_fav": "Favoritos", "t_export": "Exportar",
    "t_save": "Guardar", "t_key": "Clave API", "t_access": "Acceso a la IA",
    "t_models": "Cargar modelos", "t_ai": "Búsqueda con IA", "t_hist": "Historial",
    "e_read": "No se pudo leer el archivo:\n{0}",
    "e_write": "No se pudo escribir el archivo:\n{0}",
    "e_ints": "Introduce números enteros.",
    "filter": "Filtro:", "fav_toggle": "★ Marcar/desmarcar favorito", "fav_remove": "Quitar de favoritos",
    "copy": "Copiar", "export": "Exportar …", "cnt": "Entradas: {0}", "cnt_f": "{0} de {1}",
    "copied": "Filas copiadas: {0}", "exported": "Filas exportadas: {0}",
    "fav_none": "Selecciona primero una o varias entradas (o haz doble clic en una entrada).",
    "exp_none": "No hay resultados que exportar.",
    "c_name": "Nombre", "c_entry": "Entrada", "c_sum": "Suma", "c_dev": "Desviación",
    "c_mean": "Significado", "c_devt": "Desv. del objetivo", "c_isp": "¿Primo?",
    "c_fac": "Factores primos", "c_qs": "Suma de dígitos", "yes": "sí", "no": "no",
    "w_lbl": "Palabra / nombre:", "calc": "Calcular", "w_enter": "Introduce una palabra o un nombre.",
    "w_val": "Valor primosófico: ", "prime_l": "número primo", "notprime_l": "no es un número primo",
    "w_single": "Palabras sueltas: ", "w_same": "Palabras con el mismo valor: ",
    "w_nolist": "ninguna en la lista (carga una lista de palabras para más)",
    "z_lbl": "Número:", "tol": "Tolerancia ±", "findw": "Buscar palabras",
    "z_info": "{0}: {1}; factores primos {2}; suma de dígitos {3}",
    "z_none": "  –  no se encontraron palabras (aumenta la tolerancia o carga una lista de palabras)",
    "crit": "Criterios", "target": "Suma objetivo:", "sumfor": "La suma vale para:",
    "m_first": "Solo el nombre", "m_full": "Nombre + apellido", "surname": "Apellido:",
    "startsw": "Empieza por:", "gender": "Género:", "gall": "todos", "gf": "femenino",
    "gm": "masculino", "own_names": "Lista de nombres propia …",
    "aih": "Sugerencias de la IA", "wish": "Deseo:",
    "wishph": "p. ej. nombres femeninos franceses que signifiquen fuerza",
    "prov": "Proveedor:", "model": "Modelo:", "loadm": "Cargar modelos", "key": "Clave API:",
    "rounds": "Rondas:", "aigo": "Buscar con IA", "savekey": "Guardar la clave ({0})",
    "where_kc": "en el llavero del sistema", "where_file": "sin cifrar en ~/.primosophie.json",
    "cancel": "Cancelar", "extra": "Adicional:", "history": "Historial …",
    "auto": "Probar otro modelo si hay errores (OpenRouter/Ollama)",
    "cache": "Reutilizar propuestas anteriores (caché)", "fromlist": "Buscar en la lista",
    "prov_ollama": "Ollama (local)",
    "cost_local": "Local: sin coste, la duración depende de tu ordenador.",
    "cost_free": "Modelos gratuitos (:free), hasta {0} solicitudes; puede haber límites por minuto/día.",
    "cost_paid": "Proveedor de pago: hasta {0} solicitudes (una por ronda), a cargo de tu cuenta.",
    "n_loaded": "Nombres propios cargados: {0}", "hitsfor": "Resultados para {1}: {0}",
    "kai_search": "La IA está buscando ({0}, {1}) …{2}",
    "kai_tip": " (Consejo: «{0}» ofrece modelos de reserva para casos de error)",
    "kai_prog": "Ronda {0}/{1}: resultados hasta ahora: {2}", "kai_wait": "Ronda {0}/{1}: esperando a la IA …",
    "kai_done": "Resultados de la IA: {0} (sumas verificadas por el programa)",
    "kai_none": "Sin resultados: prueba más rondas o algo de tolerancia",
    "kai_abort": "Cancelado – resultados de las rondas completadas: {0}",
    "kai_cache": "Caché: {0} propuestas anteriores comprobadas, {1} resultados",
    "kai_small": "La suma objetivo es menor que el valor del apellido.",
    "kai_need": "Indica una clave API y un modelo para {0}. Puedes guardar la clave con la casilla; si no, define la variable de entorno {1}.",
    "key_first": "Introduce primero la clave de {0}.",
    "loadingm": "Cargando lista de modelos …", "nomodels": "No se encontraron modelos",
    "nmodels": "Modelos cargados de {1}: {0}",
    "sys_changed": "Valores de las letras cambiados: vuelve a buscar",
    "save_err": "No se pudieron escribir los ajustes en {0}.",
    "h_title": "Historial de búsquedas", "h_time": "Hora", "h_wish": "Deseo", "h_goal": "Objetivo",
    "h_prov": "Proveedor · modelo", "h_hits": "Resultados", "h_nowish": "(sin deseo)",
    "h_apply": "Aplicar", "h_again": "Buscar de nuevo", "h_clear": "Vaciar historial",
    "h_close": "Cerrar", "h_clearq": "¿Borrar todo el historial?",
    "l_hint": "Una palabra o nombre por línea (también separados por ; o ,):",
    "check": "Comprobar", "l_file": "Cargar archivo …", "target_opt": "Suma objetivo (opcional):",
    "l_loaded": "Entradas cargadas: {0}", "l_badtarget": "La suma objetivo debe ser un número entero.",
    "listdone": "Entradas calculadas: {0}", "listskip": ", omitidas (sin letras): {0}",
    "fav_hint": "Entradas marcadas con ★ (doble clic en una tabla de resultados o botón «{0}»). Guardadas en ~/.primosophie_favoriten.json.",
    "worda": "Palabra A:", "wordb": "Palabra B:", "cmp": "Comparar", "twowords": "Introduce dos palabras.",
    "equal": "Mismo valor: las palabras son primosóficamente equivalentes.",
    "diffsum": "Diferencia: {0}, suma: {1}", "gcd": "Máximo común divisor: {0} ({1})",
    "nogcd": "Sin factores primos comunes.", "commonf": "Factores primos comunes: {0}",
    "e_api": "Error de API {0}: {1}", "e_to1": "Tiempo de espera agotado al conectar con la API",
    "e_noconn": "Sin conexión con la API: {0}",
    "e_to2": "Tiempo de espera agotado: la API no respondió a tiempo",
    "e_net": "Error de red o de respuesta: {0}", "e_chat": "Error de API: {0}",
    "e_empty": "La API no devolvió respuesta (selección vacía)", "e_nomodel": "Ningún modelo disponible",
    "mk_switch": "{0} no utilizable ({1}) – cambiando a {2} …",
    "mk_nolist": "{0} no devolvió una lista utilizable – cambiando a {1} …",
    "ksys": "Ayudas a buscar nombres para una aplicación de Primosophie. Responde únicamente con un array JSON válido, sin texto antes ni después.",
    "p1": "Cada letra tiene un valor numérico fijo ({0}): {1}.",
    "p2": "El valor de un nombre es la suma de los valores de sus letras.",
    "p3": "Se buscan nombres de pila. Deseo: {0}.", "p3none": "sin requisitos especiales",
    "p4": "El apellido «{0}» tiene el valor {1}. La suma total debe ser {2}{3}, por tanto el nombre solo {4}{3}.",
    "p4b": "El nombre debe tener el valor {0}{1}.", "ptol": " (tolerancia ±{0})",
    "p5": "El nombre debe empezar por «{0}».",
    "p6": "Intentos anteriores con la suma del nombre calculada exactamente por el programa (no los repitas, pero aprende de ellos: nombres parecidos con una letra más o menos pueden alcanzar la suma objetivo):",
    "p7": "Requisito adicional del usuario: {0}",
    "p8": 'Indica {0} nombres de pila nuevos y realmente existentes como array JSON: [{"name": "...", "significado": "muy breve"}]. Calcula tú mismo la suma si es posible; el programa la verificará de nuevo.',
},
}
LANG = "de"


def set_sprache(code):
    """Oberflächensprache setzen (unbekannte Codes ergeben Deutsch)."""
    global LANG
    LANG = code if code in L else "de"


def tr(key, *args):
    """Text in der aktuellen Sprache; {0}, {1} … werden durch args ersetzt."""
    s = L[LANG].get(key) or L["de"].get(key, key)
    return re.sub(r"\{(\d+)\}", lambda m: str(args[int(m.group(1))]), s)


def erkenne_sprache():
    """Sprache des Systems (de/en/fr/es), sonst Deutsch."""
    kandidaten = [os.environ.get(v, "") for v in ("LC_ALL", "LC_MESSAGES", "LANG")]
    if sys.platform.startswith("win"):
        try:
            import ctypes
            lid = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0xFF
            kandidaten.append({0x07: "de", 0x09: "en", 0x0C: "fr", 0x0A: "es"}.get(lid, ""))
        except Exception:
            pass
    for k in kandidaten:
        if k[:2].lower() in L:
            return k[:2].lower()
    return "de"


def cap(s):
    return s[:1].upper() + s[1:]


def anbieter_name(a):
    """Anzeigename eines Anbieters (intern bleibt der Schlüssel unverändert)."""
    return tr("prov_ollama") if a == "Ollama (lokal)" else a


def system_name():
    return tr("sys_" + _system)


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
        raise ApiFehler(tr("e_api", e.code, msg or e.reason), e.code)
    except urllib.error.URLError as e:
        if isinstance(e.reason, (TimeoutError, socket.timeout)):
            raise ApiFehler(tr("e_to1"), 408)
        raise ApiFehler(tr("e_noconn", e.reason))
    except (TimeoutError, socket.timeout):
        raise ApiFehler(tr("e_to2"), 408)
    except (OSError, ValueError) as e:
        raise ApiFehler(tr("e_net", e))


def claude_anfrage(prompt, api_key, modell=KI_MODELL, system=None,
                   timeout=120):
    """Eine Anfrage an die Claude-API (nur Standardbibliothek)."""
    body = {"model": modell, "max_tokens": 4000,
            "messages": [{"role": "user", "content": prompt}]}
    body["system"] = system or tr("ksys")
    antwort = _http_json(KI_URL, body, {
        "content-type": "application/json", "x-api-key": api_key,
        "anthropic-version": "2023-06-01"}, timeout)
    return "".join(b.get("text", "") for b in antwort.get("content", [])
                   if b.get("type") == "text")


def openai_anfrage(prompt, api_key, modell, system=None, timeout=180):
    """OpenAI: zuerst die Responses-API, bei 404 die Chat-Completions-API."""
    system = system or tr("ksys")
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


def chat_anfrage(basis, prompt, api_key, modell, system=None, timeout=180):
    """OpenAI-kompatible Chat-Completions-API (OpenRouter, Ollama, ...)."""
    system = system or tr("ksys")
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
            raise ApiFehler(tr("e_chat", err.get("message") or err),
                            code if isinstance(code, int) else None)
        raise ApiFehler(tr("e_empty"))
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


def _bedeutung(d):
    """Die KI nennt den Schlüssel je nach Prompt-Sprache bedeutung, meaning,
    signification oder significado."""
    for k in ("bedeutung", "meaning", "signification", "significado"):
        if d.get(k):
            return str(d[k]).strip()
    return ""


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
            erg.append((str(d["name"]).strip(), _bedeutung(d)))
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
                    self._melde(tr("mk_switch", modell, e, self.modelle[self.i]))
                continue
            if not ki_parse(text) and self.i + 1 < len(self.modelle):
                self.i += 1
                self._melde(tr("mk_nolist", modell, self.modelle[self.i]))
                continue
            return text
        raise letzter or ApiFehler(tr("e_nomodel"))


def ki_prompt(wunsch, vor_ziel, toleranz, nachname, nach_wert, ziel, anfang,
              versucht, anzahl, zusatz=""):
    alphabet = ", ".join(f"{b.upper()}={TABELLE[b]}" for b in BUCHSTABEN)
    zeilen = [tr("p1", system_name(), alphabet), tr("p2"),
              tr("p3", wunsch or tr("p3none"))]
    tol = tr("ptol", toleranz) if toleranz else ""
    if nachname:
        zeilen.append(tr("p4", nachname, nach_wert, ziel, tol, vor_ziel))
    else:
        zeilen.append(tr("p4b", vor_ziel, tol))
    if anfang:
        zeilen.append(tr("p5", anfang.upper()))
    if versucht:
        nah = sorted(versucht.values(), key=lambda t: abs(t[1] - vor_ziel))[:40]
        zeilen.append(tr("p6"))
        zeilen.append("; ".join(f"{n}={s}" for n, s, _ in nah))
    if zusatz:
        zeilen.append(tr("p7", zusatz))
    zeilen.append(tr("p8", anzahl))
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
        raise ValueError(tr("kai_small"))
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
        meldung(tr("kai_cache", len(versucht), len(treffer)))
        if treffer and teilergebnis:
            teilergebnis(sortiert())
    for r in range(1, runden + 1):
        if abgebrochen():
            break
        prompt = ki_prompt(wunsch, vor_ziel, toleranz,
                           "" if nur_vorname else nachname, nach_wert, ziel,
                           anf, versucht, pro_runde, zusatz)
        meldung(tr("kai_wait", r, runden))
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


class WahlBox(ttk.Combobox):
    """Auswahlfeld mit sprachunabhängigen Schlüsseln: Angezeigt wird die
    Übersetzung, die Variable enthält den Schlüssel (so bleibt die Auswahl beim
    Sprachwechsel erhalten)."""

    def __init__(self, parent, var, optionen, anzeige=tr, width=20, command=None):
        self._anz = tk.StringVar()
        super().__init__(parent, textvariable=self._anz, state="readonly", width=width)
        self.var, self.optionen, self.anzeige = var, list(optionen), anzeige
        self.befehl = command
        self.bind("<<ComboboxSelected>>", self._gewaehlt)
        self.aktualisieren()

    def aktualisieren(self):
        self.configure(values=[self.anzeige(k) for k in self.optionen])
        if self.var.get() not in self.optionen:
            self.var.set(self.optionen[0])
        self._anz.set(self.anzeige(self.var.get()))

    def _gewaehlt(self, _e=None):
        anz = self._anz.get()
        for k in self.optionen:
            if self.anzeige(k) == anz:
                self.var.set(k)
                break
        if self.befehl:
            self.befehl()


class Ergebnisliste(ttk.Frame):
    """Ergebnistabelle mit Filter, Sortierung (Klick auf den Spaltenkopf),
    Kopieren, Export (CSV/TXT) und Favoriten (Doppelklick oder Button).
    spalten: [(Titel-Schlüssel, Breite, Ausrichtung, Art)], Art: text | int |
    abw | bool. Die Daten sind sprachneutral, nur die Anzeige wird übersetzt.
    Die erste Spalte enthält den Namen (für Favoriten)."""

    def __init__(self, parent, app, spalten, info_spalte=None, fav_spalte=True,
                 fav_knopf="fav_toggle"):
        super().__init__(parent)
        self.app, self.spalten, self.info_spalte = app, spalten, info_spalte
        self.fav_spalte, self.fav_knopf = fav_spalte, fav_knopf
        self.daten, self.ansicht, self.sortierung = [], [], None

        leiste = ttk.Frame(self)
        leiste.pack(fill="x", pady=(0, 4))
        self.l_filter = ttk.Label(leiste)
        self.l_filter.pack(side="left")
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self.zeige())
        ttk.Entry(leiste, textvariable=self.filter_var, width=16).pack(
            side="left", padx=(4, 10))
        self.b_fav = None
        if fav_knopf:
            self.b_fav = ttk.Button(leiste, command=self.fav_umschalten)
            self.b_fav.pack(side="left")
        self.b_kop = ttk.Button(leiste, command=self.kopieren)
        self.b_kop.pack(side="left", padx=4)
        self.b_exp = ttk.Button(leiste, command=self.exportieren)
        self.b_exp.pack(side="left")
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
        self.retranslate()

    def retranslate(self):
        """Beschriftungen in der aktuellen Sprache setzen."""
        self.l_filter.configure(text=tr("filter"))
        if self.b_fav:
            self.b_fav.configure(text=tr(self.fav_knopf))
        self.b_kop.configure(text=tr("copy"))
        self.b_exp.configure(text=tr("export"))
        self.zeige()

    # ---- Darstellung
    @staticmethod
    def _zelle(art, v):
        if v is None:
            return "–" if art == "abw" else ""
        if art == "abw":
            return f"{v:+d}" if v else "0"
        if art == "bool":
            return tr("yes") if v else tr("no")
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
            self.tv.heading(f"c{i}", text=tr(titel) + pfeil(i),
                            command=lambda i=i: self.sortiere(i))

    def _schluessel(self, i, zeile):
        if i == -1:
            return zeile[0] not in self.app.favoriten  # Favoriten zuerst
        v, art = zeile[i], self.spalten[i][3]
        if v is None:
            return (True, 0)
        if art == "abw":
            return (False, abs(v))
        if art in ("int", "bool"):
            return (False, int(v))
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

    def _text(self, z):
        """Angezeigter Text einer Zeile (für den Filter)."""
        return " ".join(self._zelle(a, v) for (_t, _b, _an, a), v
                        in zip(self.spalten, z) if v is not None)

    def zeige(self):
        auswahl = {self.ansicht[int(i)][0] for i in self.tv.selection()
                   if int(i) < len(self.ansicht)}
        f = self.filter_var.get().strip().casefold()
        zeilen = [z for z in self.daten if not f or f in self._text(z).casefold()]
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
            text=tr("cnt_f", len(zeilen), len(self.daten)) if f
            else tr("cnt", len(zeilen)))

    # ---- Aktionen
    def _gewaehlt(self):
        return [self.ansicht[int(i)] for i in self.tv.selection()]

    def _paar(self, zeile):
        info = zeile[self.info_spalte] if self.info_spalte is not None else ""
        return (str(zeile[0]), "" if info is None else str(info))

    def fav_umschalten(self):
        zeilen = self._gewaehlt()
        if not zeilen:
            messagebox.showinfo(tr("t_fav"), tr("fav_none"))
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
        self.zaehler.configure(text=tr("copied", len(zeilen)))

    def _csv_zelle(self, art, v):
        text = self._zelle(art, v)
        # Tabellenkalkulationen würden Text mit = + - @ am Anfang als Formel lesen
        if art == "text" and text[:1] in ("=", "+", "-", "@"):
            text = "'" + text
        return text

    def exportieren(self):
        if not self.ansicht:
            messagebox.showinfo(tr("t_export"), tr("exp_none"))
            return
        pfad = filedialog.asksaveasfilename(
            title=tr("dlg_save"), defaultextension=".csv",
            filetypes=[(tr("ft_csv"), "*.csv"), (tr("ft_txtf"), "*.txt")])
        if not pfad:
            return
        kopf = [tr(t) for t, *_r in self.spalten]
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
            messagebox.showerror(tr("t_export"), tr("e_write", e))
            return
        self.zaehler.configure(text=tr("exported", len(self.ansicht)))


class App(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=10)
        self.master = master
        self.pack(fill="both", expand=True)
        self.eigene_woerter = []
        self.eigene_namen = []
        self._reg = []        # (Widget, Option, Schlüssel): feste Beschriftungen
        self._relabel = []    # Funktionen für Texte mit Platzhaltern
        self._boxen = []      # WahlBox-Felder (Anzeige wird übersetzt)
        self._tab_keys = []

        master.title("Primosophie")
        master.geometry("960x920")
        master.minsize(780, 620)

        self._cfg = einstellungen_laden()
        sp = self._cfg.get("sprache")
        set_sprache("fr")  # Oberfläche nur auf Französisch
        setze_system(self._cfg.get("system"))
        self.favoriten = favoriten_laden()
        self.verlauf = verlauf_laden()
        self.listen = []
        self.umlaut = tk.BooleanVar(value=True)
        self.dunkel = tk.BooleanVar(value=bool(self._cfg.get("dunkel", False)))
        self.schrift = tk.StringVar(value=str(self._cfg.get("schrift", 10)))
        self.system = tk.StringVar(value=_system)
        self.sprache = tk.StringVar(value=LANG)

        kopf = self._t(ttk.LabelFrame(self, padding=8), "settings")
        kopf.pack(fill="x")
        kopf.columnconfigure(0, weight=1)
        self._t(ttk.Checkbutton(kopf, variable=self.umlaut), "ae").grid(
            row=0, column=0, columnspan=4, sticky="w")
        z1 = ttk.Frame(kopf)
        z1.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(6, 0))
        self._t(ttk.Button(z1, command=self.woerter_laden), "wl_load").pack(side="left")
        self.status_w = ttk.Label(z1)
        self.status_w.pack(side="left", padx=14)
        self._relabel.append(self._status_w)
        self._t(ttk.Button(z1, command=self.alphabet), "alpha").pack(side="left")
        z2 = ttk.Frame(kopf)
        z2.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        self._t(ttk.Label(z2), "lv").pack(side="left")
        self.b_system = self._wahl(
            z2, self.system, list(SYSTEME), anzeige=lambda k: tr("sys_" + k),
            width=40, command=self.system_gewechselt)
        self.b_system.pack(side="left", padx=6)
        self._t(ttk.Checkbutton(z2, variable=self.dunkel, command=self.anwenden_design),
                "dark").pack(side="left", padx=(16, 6))
        self._t(ttk.Label(z2), "font").pack(side="left", padx=(10, 0))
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
        self._status_w()
        self.fav_tab_fuellen()
        self.anwenden_design(speichern=False)

    # ---------------- Übersetzung ----------------
    def _t(self, widget, key, opt="text"):
        """Beschriftung setzen und für den Sprachwechsel merken."""
        widget.configure(**{opt: tr(key)})
        self._reg.append((widget, opt, key))
        return widget

    def _wahl(self, parent, var, optionen, anzeige=tr, width=20, command=None):
        box = WahlBox(parent, var, optionen, anzeige, width, command)
        self._boxen.append(box)
        return box

    def _neuer_tab(self, key):
        f = ttk.Frame(self.nb, padding=10)
        self.nb.add(f, text=tr(key))
        self._tab_keys.append(key)
        return f

    def sprache_gewechselt(self):
        set_sprache(self.sprache.get())
        self.uebersetzen()
        self.einstellungen_sichern(meldung=False)

    def uebersetzen(self):
        """Alle Texte in der aktuellen Sprache neu setzen. Eingaben und
        Ergebnistabellen bleiben erhalten; Textausgaben werden neu erzeugt."""
        for w, opt, key in self._reg:
            w.configure(**{opt: tr(key)})
        for i, key in enumerate(self._tab_keys):
            self.nb.tab(i, text=tr(key))
        for box in self._boxen:
            box.aktualisieren()
        for liste in self.listen:
            liste.retranslate()
        for fn in self._relabel:
            fn()
        if self.w_eingabe.get().strip() and self.w_aus.get("1.0", "end").strip():
            self.berechnen()
        if self.v_aus.get("1.0", "end").strip():
            self.vergleichen()
        if str(self.z_info.cget("text")):
            self.suche_zahl()
        if self.l_liste.daten:
            self.liste_pruefen()
        else:
            self.l_status.configure(text="")
        if str(self.k_knopf.cget("state")) != "disabled":
            self.n_status.configure(text="")

    def _status_w(self):
        n = len(self.eigene_woerter)
        self.status_w.configure(text=tr("wl_n2", len(WOERTER), n) if n
                                else tr("wl_n", len(WOERTER)))

    # ---------------- Hilfen ----------------
    def ae(self):
        return self.umlaut.get()

    def alle_woerter(self):
        return list(WOERTER) + list(NAMEN_W) + list(NAMEN_M) + \
            self.eigene_woerter

    def alphabet(self):
        zeilen = ["  ".join(f"{b.upper()}={TABELLE[b]}" for b in BUCHSTABEN[i:i + 7])
                  for i in range(0, 26, 7)]
        messagebox.showinfo(tr("alpha_t", system_name()), "\n".join(zeilen))

    @staticmethod
    def _dateitypen():
        return [(tr("ft_txt"), "*.txt *.csv"), (tr("ft_all"), "*.*")]

    def woerter_laden(self):
        pfad = filedialog.askopenfilename(title=tr("dlg_wl"),
                                          filetypes=self._dateitypen())
        if not pfad:
            return
        try:
            self.eigene_woerter = lade_liste(pfad)
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror(tr("t_err"), tr("e_read", e))
            return
        self._status_w()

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
        spalten = [("c_entry", 240, "w", "text"), ("c_sum", 80, "center", "int"),
                   ("c_dev", 90, "center", "abw")]
        if info:
            spalten.append(("c_mean", 300, "w", "text"))
        liste = self._neue_liste(parent, spalten, info_spalte=3 if info else None)
        return liste, liste

    @staticmethod
    def _fuelle(tv, erg):
        tv.setze(erg)

    # ---------------- Tab 1: Wort berechnen ----------------
    def _tab_wort(self):
        f = self._neuer_tab("tab0")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        zeile.columnconfigure(1, weight=1)
        self.w_eingabe = tk.StringVar()
        self._t(ttk.Label(zeile), "w_lbl").grid(row=0, column=0, sticky="w")
        e = ttk.Entry(zeile, textvariable=self.w_eingabe)
        e.grid(row=0, column=1, sticky="ew", padx=6)
        e.bind("<Return>", lambda _ev: self.berechnen())
        self._t(ttk.Button(zeile, command=self.berechnen), "calc").grid(row=0, column=2)

        self.w_aus = self._text_widget(f)
        self.w_aus.pack(fill="both", expand=True, pady=(8, 0))

    def berechnen(self):
        text = self.w_eingabe.get().strip()
        self._leeren(self.w_aus)
        if not normalisieren(text, self.ae()):
            messagebox.showinfo(tr("t_input"), tr("w_enter"))
            return
        a = self.w_aus
        teile = zerlegung(text, self.ae())
        s = sum(w for _, w in teile)
        self._schreibe(a, f"{text}\n", "titel")
        self._schreibe(a, " + ".join(f"{b}({w})" for b, w in teile) + "\n\n", "hinweis")
        self._schreibe(a, tr("w_val"), "titel")
        self._schreibe(a, f"{s}\n", "zahl")
        art = cap(tr("prime_l") if ist_prim(s) else tr("notprime_l"))
        self._schreibe(a, f"   {art} · {tr('c_fac')}: {faktoren_text(s)}\n")
        self._schreibe(a, f"   {tr('c_qs')}: {quersumme(s)}\n\n")

        woerter = text.split()
        if len(woerter) > 1:
            self._schreibe(a, tr("w_single"), "titel")
            self._schreibe(a, ", ".join(f"{w} = {wert(w, self.ae())}" for w in woerter) + "\n\n")

        gleiche = [t for t in finde(self.alle_woerter(), s, 0, self.ae())
                   if normalisieren(t[0], self.ae()) != normalisieren(text, self.ae())]
        self._schreibe(a, tr("w_same"), "titel")
        if gleiche:
            self._schreibe(a, ", ".join(t[0] for t in gleiche[:60]) + "\n")
        else:
            self._schreibe(a, tr("w_nolist") + "\n", "hinweis")

    # ---------------- Tab 2: Zahl -> Wörter ----------------
    def _tab_zahl(self):
        f = self._neuer_tab("tab1")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        self.z_zahl = tk.StringVar(value="999")
        self.z_tol = tk.StringVar(value="0")
        self._t(ttk.Label(zeile), "z_lbl").pack(side="left")
        e = ttk.Entry(zeile, textvariable=self.z_zahl, width=10)
        e.pack(side="left", padx=6)
        e.bind("<Return>", lambda _ev: self.suche_zahl())
        self._t(ttk.Label(zeile), "tol").pack(side="left", padx=(12, 0))
        ttk.Spinbox(zeile, from_=0, to=50, textvariable=self.z_tol,
                    width=5).pack(side="left", padx=6)
        self._t(ttk.Button(zeile, command=self.suche_zahl), "findw").pack(
            side="left", padx=12)

        self.z_info = ttk.Label(f, text="", wraplength=780, style="Hinweis.TLabel")
        self.z_info.pack(fill="x", pady=8)
        rahmen, self.z_tv = self._treffer_tabelle(f)
        rahmen.pack(fill="both", expand=True)

    def suche_zahl(self):
        try:
            n = int(self.z_zahl.get())
            tol = int(self.z_tol.get() or 0)
        except ValueError:
            messagebox.showwarning(tr("t_input"), tr("e_ints"))
            return
        art = tr("prime_l") if ist_prim(n) else tr("notprime_l")
        text = tr("z_info", n, art, faktoren_text(n), quersumme(n))
        erg = finde(self.alle_woerter(), n, tol, self.ae())
        self._fuelle(self.z_tv, erg)
        self.z_info.configure(text=text + ("" if erg else tr("z_none")))

    # ---------------- Tab 3: Namen vorschlagen ----------------
    def _tab_namen(self):
        f = self._neuer_tab("tab2")
        self._namen_tab = f
        opt = self._t(ttk.LabelFrame(f, padding=8), "crit")
        opt.pack(fill="x")

        self.n_ziel = tk.StringVar(value="211")
        self.n_tol = tk.StringVar(value="0")
        self.n_nach = tk.StringVar()
        self.n_anf = tk.StringVar()
        self.n_modus = tk.StringVar(value="m_first")
        self.n_geschl = tk.StringVar(value="gall")

        self._t(ttk.Label(opt), "target").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Entry(opt, textvariable=self.n_ziel, width=8).grid(row=0, column=1, sticky="w", padx=6)
        self._t(ttk.Label(opt), "tol").grid(row=0, column=2, sticky="e")
        ttk.Spinbox(opt, from_=0, to=50, textvariable=self.n_tol,
                    width=5).grid(row=0, column=3, sticky="w", padx=6)

        self._t(ttk.Label(opt), "sumfor").grid(row=1, column=0, sticky="w", pady=3)
        self.b_modus = self._wahl(opt, self.n_modus, ["m_first", "m_full"], width=22)
        self.b_modus.grid(row=1, column=1, columnspan=2, sticky="w", padx=6)
        self._t(ttk.Label(opt), "surname").grid(row=1, column=3, sticky="e")
        ttk.Entry(opt, textvariable=self.n_nach, width=20).grid(row=1, column=4, padx=6)

        self._t(ttk.Label(opt), "startsw").grid(row=2, column=0, sticky="w", pady=3)
        ttk.Entry(opt, textvariable=self.n_anf, width=4).grid(row=2, column=1, sticky="w", padx=6)
        self._t(ttk.Label(opt), "gender").grid(row=2, column=2, sticky="e")
        self.b_geschl = self._wahl(opt, self.n_geschl, ["gall", "gf", "gm"], width=11)
        self.b_geschl.grid(row=2, column=3, sticky="w", padx=6)
        self._t(ttk.Button(opt, command=self.namen_laden), "own_names").grid(
            row=2, column=4, padx=6)

        ki = self._t(ttk.LabelFrame(f, padding=8), "aih")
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

        self._t(ttk.Label(ki), "wish").grid(row=0, column=0, sticky="w")
        ttk.Entry(ki, textvariable=self.k_wunsch).grid(
            row=0, column=1, columnspan=4, sticky="ew", padx=6)
        self._t(ttk.Label(ki, style="Hinweis.TLabel"), "wishph").grid(
            row=1, column=1, columnspan=4, sticky="w", padx=6)
        self._t(ttk.Label(ki), "prov").grid(row=2, column=0, sticky="w", pady=3)
        self.b_anbieter = self._wahl(ki, self.k_anbieter, ANBIETER,
                                     anzeige=anbieter_name, width=20,
                                     command=self.anbieter_gewechselt)
        self.b_anbieter.grid(row=2, column=1, sticky="w", padx=6)
        self._t(ttk.Label(ki), "model").grid(row=2, column=2, sticky="e")
        self.k_modell_cb = ttk.Combobox(
            ki, textvariable=self.k_modell, width=26, values=self._modell_ids[start])
        self.k_modell_cb.grid(row=2, column=3, padx=6)
        self._t(ttk.Button(ki, command=self.modelle_holen), "loadm").grid(
            row=2, column=4, padx=6)
        self._t(ttk.Label(ki), "key").grid(row=3, column=0, sticky="w", pady=3)
        ttk.Entry(ki, textvariable=self.k_key, show="•").grid(
            row=3, column=1, sticky="ew", padx=6)
        self._t(ttk.Label(ki), "rounds").grid(row=3, column=2, sticky="e")
        ttk.Spinbox(ki, from_=1, to=8, textvariable=self.k_runden,
                    width=4).grid(row=3, column=3, sticky="w", padx=6)
        self.k_knopf = self._t(ttk.Button(ki, command=self.ki_starten), "aigo")
        self.k_knopf.grid(row=3, column=4, padx=6)
        self.c_speichern = ttk.Checkbutton(
            ki, variable=self.k_speichern, command=self.einstellungen_sichern)
        self.c_speichern.grid(row=4, column=0, columnspan=4, sticky="w", pady=(2, 0))
        self._relabel.append(self._savekey)
        self._savekey()
        self.k_stop = self._t(ttk.Button(ki, command=self.ki_abbrechen,
                                         state="disabled"), "cancel")
        self.k_stop.grid(row=4, column=4, padx=6, pady=(2, 0))
        self._t(ttk.Label(ki), "extra").grid(row=5, column=0, sticky="w", pady=3)
        ttk.Entry(ki, textvariable=self.k_zusatz).grid(
            row=5, column=1, columnspan=3, sticky="ew", padx=6)
        self._t(ttk.Button(ki, command=self.verlauf_dialog), "history").grid(
            row=5, column=4, padx=6)
        opt2 = ttk.Frame(ki)
        opt2.grid(row=6, column=0, columnspan=5, sticky="w")
        self._t(ttk.Checkbutton(opt2, variable=self.k_auto), "auto").pack(side="left")
        self._t(ttk.Checkbutton(opt2, variable=self.k_cache), "cache").pack(
            side="left", padx=(16, 0))
        self.k_prog = ttk.Progressbar(ki, mode="determinate", maximum=4, value=0)
        self.k_prog.grid(row=7, column=0, columnspan=5, sticky="ew", pady=(6, 0))
        self.k_kosten = ttk.Label(ki, text="", style="Hinweis.TLabel")
        self.k_kosten.grid(row=8, column=0, columnspan=5, sticky="w", pady=(2, 0))
        self.k_runden.trace_add("write", lambda *_: self.kosten_hinweis())
        self._relabel.append(self.kosten_hinweis)
        self.kosten_hinweis()

        knopf = ttk.Frame(f)
        knopf.pack(fill="x", pady=8)
        self._t(ttk.Button(knopf, command=self.suche_namen), "fromlist").pack(side="left")
        self.n_status = ttk.Label(knopf, text="")
        self.n_status.pack(side="left", padx=12)
        rahmen, self.n_tv = self._treffer_tabelle(f, info=True)
        rahmen.pack(fill="both", expand=True)

    def _savekey(self):
        ort = tr("where_kc") if tresor_verfuegbar() else tr("where_file")
        self.c_speichern.configure(text=tr("savekey", ort))

    def namen_laden(self):
        pfad = filedialog.askopenfilename(title=tr("dlg_nl"),
                                          filetypes=self._dateitypen())
        if not pfad:
            return
        try:
            self.eigene_namen = lade_liste(pfad)
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror(tr("t_err"), tr("e_read", e))
            return
        self.n_status.configure(text=tr("n_loaded", len(self.eigene_namen)))

    def suche_namen(self):
        try:
            ziel = int(self.n_ziel.get())
            tol = int(self.n_tol.get() or 0)
        except ValueError:
            messagebox.showwarning(tr("t_input"), tr("e_ints"))
            return
        g = self.n_geschl.get()
        namen = list(self.eigene_namen)
        if g in ("gall", "gf"):
            namen += NAMEN_W
        if g in ("gall", "gm"):
            namen += NAMEN_M
        erg = finde(namen, ziel, tol, self.ae(), self.n_anf.get(),
                    self.n_nach.get(), self.n_modus.get() == "m_first")
        self._fuelle(self.n_tv, erg)
        self.n_status.configure(text=tr("hitsfor", len(erg), ziel) +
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
                 "system": _system, "sprache": LANG, "auto": bool(self.k_auto.get()),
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
            messagebox.showwarning(tr("t_save"), tr("save_err", EINSTELLUNGEN))
        return ok

    def modelle_holen(self):
        anbieter = self.k_anbieter.get()
        key = self.k_key.get().strip()
        if not key and anbieter not in OHNE_SCHLUESSEL:
            messagebox.showinfo(tr("t_key"), tr("key_first", anbieter_name(anbieter)))
            return
        self.n_status.configure(text=tr("loadingm"))
        self.master.update_idletasks()
        try:
            ids = modelle_laden(anbieter, key)
        except RuntimeError as e:
            self.n_status.configure(text="")
            messagebox.showerror(tr("t_models"), str(e))
            return
        if not ids:
            self.n_status.configure(text=tr("nomodels"))
            return
        self._modell_ids[anbieter] = ids
        self.k_modell_cb.configure(values=ids)
        if self.k_modell.get() not in ids:
            self.k_modell.set(ids[0])
        self.einstellungen_sichern(meldung=False)
        self.n_status.configure(text=tr("nmodels", len(ids), anbieter_name(anbieter)))

    def kosten_hinweis(self):
        a = self.k_anbieter.get()
        try:
            n = max(1, min(8, int(self.k_runden.get() or 4)))
        except ValueError:
            n = 4
        if a == "Ollama (lokal)":
            t = tr("cost_local")
        elif a == "OpenRouter (free)":
            t = tr("cost_free", n)
        else:
            t = tr("cost_paid", n)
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
            messagebox.showwarning(tr("t_input"), tr("e_ints"))
            return
        anbieter = self.k_anbieter.get()
        modell = self.k_modell.get().strip()
        key = self.k_key.get().strip()
        if (not key and anbieter not in OHNE_SCHLUESSEL) or not modell:
            messagebox.showinfo(
                tr("t_access"),
                tr("kai_need", anbieter_name(anbieter), ANBIETER_ENV[anbieter]))
            return
        self.einstellungen_sichern()
        wunsch = self.k_wunsch.get().strip()
        zusatz = self.k_zusatz.get().strip()
        nur_vorname = self.n_modus.get() == "m_first"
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
                hinweis = tr("kai_tip", tr("loadm"))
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
        self.n_status.configure(
            text=tr("kai_search", anbieter_name(anbieter), modell, hinweis))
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
        self.n_status.configure(text=tr("kai_abort", len(self.k_teil)))

    def _ki_ende(self):
        self.k_knopf.configure(state="normal")
        self.k_stop.configure(state="disabled")

    def _ki_worker(self, args, q):
        def fortschritt(r, n, t):
            q.put(("prog", r))
            q.put(("status", tr("kai_prog", r, n, t)))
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
                        text=tr("kai_done", len(daten)) if daten else tr("kai_none"))
                    self._ki_ende()
                    self._cache_sichern()
                    self._verlauf_eintragen(len(daten))
                    return
                elif art == "fehler":
                    messagebox.showerror(tr("t_ai"), daten)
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
        self.n_modus.set("m_first" if e.get("nur_vorname", True) else "m_full")
        self.b_modus.aktualisieren()
        self.n_nach.set(e.get("nachname", ""))
        self.n_anf.set(e.get("anfang", ""))
        self.k_runden.set(str(e.get("runden", 4)))
        self.k_zusatz.set(e.get("zusatz", ""))
        if e.get("anbieter") in ANBIETER:
            self.k_anbieter.set(e["anbieter"])
            self.b_anbieter.aktualisieren()
            self.anbieter_gewechselt()
            if e.get("modell"):
                self.k_modell.set(e["modell"])

    def verlauf_dialog(self):
        win = tk.Toplevel(self.master)
        win.title(tr("h_title"))
        win.geometry("780x380")
        win.transient(self.master)
        win.configure(background=FARBEN[bool(self.dunkel.get())]["bg"])
        rahmen = ttk.Frame(win, padding=8)
        rahmen.pack(fill="both", expand=True)
        spalten = [("zeit", tr("h_time"), 120), ("wunsch", tr("h_wish"), 260),
                   ("ziel", tr("h_goal"), 60), ("anbieter", tr("h_prov"), 250),
                   ("treffer", tr("h_hits"), 60)]
        tv = ttk.Treeview(rahmen, columns=[c[0] for c in spalten], show="headings",
                          selectmode="browse")
        for sp, titel, breite in spalten:
            tv.heading(sp, text=titel)
            tv.column(sp, width=breite, anchor="w")
        eintraege = list(reversed(self.verlauf))  # neueste zuerst
        for i, e in enumerate(eintraege):
            tv.insert("", "end", iid=str(i), values=(
                e.get("zeit", ""), e.get("wunsch") or tr("h_nowish"),
                e.get("ziel", ""),
                f"{anbieter_name(e.get('anbieter', ''))} · {e.get('modell', '')}",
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
            if messagebox.askyesno(tr("t_hist"), tr("h_clearq"), parent=win):
                self.verlauf.clear()
                verlauf_speichern([])
                eintraege.clear()
                kinder = tv.get_children()
                if kinder:
                    tv.delete(*kinder)

        tv.bind("<Double-1>", lambda _e: uebernehmen())
        knoepfe = ttk.Frame(rahmen)
        knoepfe.pack(fill="x", pady=(8, 0))
        ttk.Button(knoepfe, text=tr("h_apply"), command=uebernehmen).pack(side="left")
        ttk.Button(knoepfe, text=tr("h_again"), command=erneut).pack(side="left", padx=6)
        ttk.Button(knoepfe, text=tr("h_clear"), command=leeren).pack(side="left")
        ttk.Button(knoepfe, text=tr("h_close"), command=win.destroy).pack(side="right")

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
        self.n_status.configure(text=tr("sys_changed"))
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
        f = self._neuer_tab("tab3")
        self._t(ttk.Label(f), "l_hint").pack(anchor="w")
        self.l_eingabe = tk.Text(f, height=7, wrap="word", padx=6, pady=6)
        self.l_eingabe.pack(fill="x", pady=(4, 0))
        zeile = ttk.Frame(f)
        zeile.pack(fill="x", pady=6)
        self.l_ziel = tk.StringVar()
        self._t(ttk.Button(zeile, command=self.liste_pruefen), "check").pack(side="left")
        self._t(ttk.Button(zeile, command=self.liste_datei), "l_file").pack(
            side="left", padx=6)
        self._t(ttk.Label(zeile), "target_opt").pack(side="left", padx=(12, 0))
        ttk.Entry(zeile, textvariable=self.l_ziel, width=8).pack(side="left", padx=6)
        self.l_status = ttk.Label(zeile, text="")
        self.l_status.pack(side="left", padx=12)
        spalten = [("c_entry", 220, "w", "text"), ("c_sum", 70, "center", "int"),
                   ("c_devt", 125, "center", "abw"),
                   ("c_isp", 80, "center", "bool"),
                   ("c_fac", 200, "w", "text"), ("c_qs", 90, "center", "int")]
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
        pfad = filedialog.askopenfilename(title=tr("dlg_li"),
                                          filetypes=self._dateitypen())
        if not pfad:
            return
        try:
            eintraege = lade_liste(pfad)
        except (OSError, UnicodeDecodeError) as e:
            messagebox.showerror(tr("t_err"), tr("e_read", e))
            return
        self.l_eingabe.delete("1.0", "end")
        self.l_eingabe.insert("1.0", "\n".join(eintraege))
        self.l_status.configure(text=tr("l_loaded", len(eintraege)))

    def liste_pruefen(self):
        eintraege = self._eintraege_aus_text(self.l_eingabe.get("1.0", "end"))
        ziel = None
        if self.l_ziel.get().strip():
            try:
                ziel = int(self.l_ziel.get())
            except ValueError:
                messagebox.showwarning(tr("t_input"), tr("l_badtarget"))
                return
        zeilen, leer = [], 0
        for e in eintraege:
            s = wert(e, self.ae())
            if s == 0:
                leer += 1
                continue
            zeilen.append((e, s, None if ziel is None else s - ziel,
                           ist_prim(s), faktoren_text(s), quersumme(s)))
        self.l_liste.setze(zeilen)
        text = tr("listdone", len(zeilen))
        if leer:
            text += tr("listskip", leer)
        self.l_status.configure(text=text)

    # ---------------- Favoriten ----------------
    def _tab_favoriten(self):
        f = self._neuer_tab("tab5")
        self._fav_tab = f
        self.fav_hinweis = ttk.Label(f, style="Hinweis.TLabel", wraplength=860)
        self.fav_hinweis.pack(anchor="w", pady=(0, 6))
        self._relabel.append(self._fav_hinweis)
        self._fav_hinweis()
        spalten = [("c_name", 240, "w", "text"), ("c_sum", 80, "center", "int"),
                   ("c_fac", 180, "w", "text"), ("c_mean", 280, "w", "text")]
        self.fav_liste = self._neue_liste(f, spalten, info_spalte=3, fav_spalte=False,
                                          fav_knopf="fav_remove")
        self.fav_liste.pack(fill="both", expand=True)

    def _fav_hinweis(self):
        self.fav_hinweis.configure(text=tr("fav_hint", tr("fav_toggle")))

    # ---------------- Tab 4: Vergleich ----------------
    def _tab_vergleich(self):
        f = self._neuer_tab("tab4")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        zeile.columnconfigure(1, weight=1)
        zeile.columnconfigure(3, weight=1)
        self.v_a = tk.StringVar()
        self.v_b = tk.StringVar()
        self._t(ttk.Label(zeile), "worda").grid(row=0, column=0)
        ttk.Entry(zeile, textvariable=self.v_a).grid(row=0, column=1, sticky="ew", padx=6)
        self._t(ttk.Label(zeile), "wordb").grid(row=0, column=2)
        eb = ttk.Entry(zeile, textvariable=self.v_b)
        eb.grid(row=0, column=3, sticky="ew", padx=6)
        eb.bind("<Return>", lambda _ev: self.vergleichen())
        self._t(ttk.Button(zeile, command=self.vergleichen), "cmp").grid(row=0, column=4)
        self.v_aus = self._text_widget(f)
        self.v_aus.pack(fill="both", expand=True, pady=(8, 0))

    def vergleichen(self):
        a, b = self.v_a.get().strip(), self.v_b.get().strip()
        self._leeren(self.v_aus)
        if not normalisieren(a, self.ae()) or not normalisieren(b, self.ae()):
            messagebox.showinfo(tr("t_input"), tr("twowords"))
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
            self._schreibe(t, tr("equal") + "\n", "titel")
        else:
            self._schreibe(t, tr("diffsum", abs(sa - sb), sa + sb) + "\n")
        g = gcd(sa, sb)
        if g > 1:
            self._schreibe(t, tr("gcd", g, faktoren_text(g)) + "\n")
        else:
            self._schreibe(t, tr("nogcd") + "\n", "hinweis")
        gem = sorted({p for p, _ in faktorisieren(sa)} & {p for p, _ in faktorisieren(sb)})
        if gem:
            self._schreibe(t, tr("commonf", ", ".join(map(str, gem))) + "\n")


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
