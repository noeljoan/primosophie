<div align="center">

# 🔢 Primosophie

**Transformez des mots et des prénoms en nombres – et trouvez les prénoms qui correspondent à n’importe quel nombre.**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-tkinter-informational)
![Dépendances](https://img.shields.io/badge/d%C3%A9pendances-aucune-brightgreen)
![IA](https://img.shields.io/badge/IA-Claude%20%C2%B7%20OpenAI%20%C2%B7%20OpenRouter%20%C2%B7%20Ollama-8A2BE2)

[English](README.md) · [Deutsch](README.de.md) · **Français** · [Español](README.es.md)

[Démarrage rapide](#-démarrage-rapide) · [Fonctionnalités](#-fonctionnalités) · [Recherche IA](#-recherche-de-prénoms-par-ia) · [Version web](#-version-web) · [Données](#-données-et-paramètres) · [Aide](#-dépannage)

<img src="docs/screenshot-hell.png" width="49%" alt="Primosophie, thème clair"> <img src="docs/screenshot-dunkel.png" width="49%" alt="Primosophie, thème sombre">

</div>

> [!NOTE]
> L’interface de l’application est actuellement en allemand ; ce README est disponible en quatre langues.

---

## ✨ Fonctionnalités

| | |
|---|---|
| 🧮 **Calculer** | Valeur, facteurs premiers, somme des chiffres et mots de même valeur |
| 🔎 **Nombre → mots** | Mots correspondant à un nombre, avec tolérance possible |
| 👶 **Trouver des prénoms** | Dans des listes ou avec l’**IA** pour une somme cible, avec nom de famille en option |
| 📋 **Vérifier des listes** | Beaucoup d’entrées d’un coup, aussi depuis un fichier |
| ⭐ **Favoris** | Double-clic pour marquer, enregistrés durablement |
| 📤 **Export** | CSV (Excel) et TXT, copie dans le presse-papiers |
| 🌙 **Confort** | Mode sombre, taille de police, valeurs des lettres au choix |
| 🔐 **Clés** | Clé API stockée en option dans le trousseau du système |
| 🌐 **Web** | Aussi disponible sous forme de page HTML unique |

## 🚀 Démarrage rapide

```bash
python3 primosophie.py
```

- **Python 3.8+** avec tkinter (en général inclus sous Windows et macOS ; Linux : `sudo apt install python3-tk`)
- **Aucun autre paquet nécessaire.** En option : `pip install keyring` pour un stockage sécurisé de la clé.

## 🧮 Méthode de calcul

Chaque lettre a une valeur fixe : **A = 1**, puis les nombres premiers.

| A | B | C | D | E | F | G | H | I | J | K | L | M |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 2 | 3 | 5 | 7 | 11 | 13 | 17 | 19 | 23 | 29 | 31 | 37 |

| N | O | P | Q | R | S | T | U | V | W | X | Y | Z |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 41 | 43 | 47 | 53 | 59 | 61 | 67 | 71 | 73 | 79 | 83 | 89 | 97 |

La valeur d’un mot est la somme de ses lettres :

```
Anna = A(1) + N(41) + N(41) + A(1) = 84
Anna Maria = 84 + 117 = 201 = 3 × 67
```

Les trémas sont résolus (ä → ae, ö → oe, ü → ue, ß → ss) ; on peut le désactiver (alors ä → a, etc.). Sous « Buchstabenwerte », en haut de la fenêtre, deux autres systèmes sont disponibles : **A=1 … Z=26** et **pythagoricien (1–9)**. Le changement efface les résultats affichés, car leurs sommes ne correspondent plus.

## 🗂 Les onglets

| Onglet | Fonction |
|---|---|
| **Wort berechnen** (calculer un mot) | Décomposition en lettres, somme, premier ?, facteurs premiers, somme des chiffres, mots de même valeur |
| **Zahl → Wörter** (nombre → mots) | Mots de la liste intégrée ou de la vôtre correspondant à un nombre (± tolérance) |
| **Namen vorschlagen** (proposer des prénoms) | Somme cible, tolérance, nom de famille, initiale, genre ; recherche dans des listes ou avec l’IA |
| **Liste prüfen** (vérifier une liste) | Une entrée par ligne (aussi séparées par `;` ou `,`), avec somme cible et écart en option |
| **Vergleich** (comparaison) | Deux mots : différence, plus grand commun diviseur, facteurs premiers communs |
| **Favoriten** (favoris) | Toutes les entrées marquées d’une ★ |

**Vos propres listes :** chargez-les via « Wortliste laden … » ou « Eigene Namensliste … » : fichier texte, une entrée par ligne (le texte après un `;` ou une tabulation est ignoré).

### Tableaux de résultats

Identiques partout : **cliquez sur l’en-tête d’une colonne** pour trier, **filtre** au-dessus des résultats, **double-clic** pour définir un favori, **copier** et **exporter** (CSV avec point-virgule pour Excel, ou TXT).

## 🤖 Recherche de prénoms par IA

L’IA **ne fait que proposer des candidats** ; tous les calculs sont faits par le programme. Après chaque tour, l’IA reçoit les vraies sommes et peut affiner ses propositions.

```mermaid
flowchart LR
    A[Souhait et somme cible] --> B[L’IA propose des prénoms]
    B --> C[Le programme calcule les sommes]
    C --> D{Résultats ?}
    D -- oui --> E[Affichage dans le tableau]
    D -- retour avec les vraies sommes --> B
```

**Marche à suivre :** onglet « Namen vorschlagen » → régler la somme cible → saisir un **souhait** (p. ex. « prénoms féminins français signifiant la force ») → choisir le fournisseur et le modèle → **Mit KI suchen**.

### Fournisseurs

| Fournisseur | Coût | Clé (variable d’environnement) |
|---|---|---|
| **Claude** (Anthropic) | payant | `ANTHROPIC_API_KEY` |
| **OpenAI** | payant | `OPENAI_API_KEY` |
| **OpenRouter (free)** | gratuit (modèles `:free`, avec limites) | `OPENROUTER_API_KEY` |
| **Ollama (local)** | gratuit, tourne sur votre ordinateur | aucune |

<details>
<summary><b>🆓 Démarrer gratuitement : OpenRouter</b></summary>

1. Créez un compte gratuit sur [openrouter.ai](https://openrouter.ai) et générez une clé API.
2. Dans l’application, choisissez le fournisseur **OpenRouter (free)** et saisissez la clé.
3. Cliquez sur **Modelle laden** – seuls les modèles se terminant par `:free` apparaissent.
4. Choisissez un modèle et lancez la recherche.

La sélection de modèles gratuits change souvent ; le modèle d’exemple prédéfini peut avoir disparu. Après le chargement de la liste, des modèles de remplacement sont aussi disponibles pour le changement automatique.
</details>

<details>
<summary><b>💻 Entièrement en local : Ollama</b></summary>

1. Installez et démarrez Ollama.
2. Téléchargez un modèle, p. ex. `ollama pull llama3.1`.
3. Dans l’application, choisissez **Ollama (lokal)** ; laissez le champ de la clé vide.

Tout reste sur votre ordinateur, sans aucun coût.
</details>

### Pratique pendant la recherche

| | |
|---|---|
| ⏹ **Annuler** | S’arrête immédiatement ; les résultats des tours terminés restent affichés |
| 📶 **Progression** | Barre par tour, avec une indication du nombre maximal de requêtes |
| 🔁 **Changement de modèle** | En cas de limite, de panne, de délai dépassé ou de réponse inutilisable, le programme essaie automatiquement d’autres modèles (OpenRouter/Ollama). Il ne change pas si la clé est fausse. |
| 🧠 **Cache** | Les propositions précédentes pour le même souhait sont vérifiées aussitôt pour une nouvelle somme cible, sans requête |
| ✍️ **Complément** | Texte libre pour l’IA, p. ex. « uniquement des prénoms rares » |
| 🕘 **Historique** | Les 50 dernières recherches, à reprendre ou à relancer |

> [!TIP]
> Les petits modèles gratuits respectent parfois mal le format de réponse demandé. Essayez un autre modèle ou davantage de tours.

## 🌐 Version web

En plus du programme de bureau, il existe deux versions web en un seul fichier. Elles fonctionnent dans n’importe quel navigateur, sans rien installer.

| Fonction | Bureau `primosophie.py` | Web `primosophie.html` | Web + IA `primosophie-ki.html` |
|---|:-:|:-:|:-:|
| Calculer, nombre → mots, prénoms depuis des listes, vérifier des listes, comparer | ✅ | ✅ | ✅ |
| Favoris, mode sombre, systèmes de lettres | ✅ | ✅ | ✅ |
| Recherche IA avec annulation et changement de modèle | ✅ | ❌ | ✅ |
| Cache et historique | ✅ | ❌ | ❌ |
| Export CSV/TXT | ✅ | ❌ (copie seulement) | ❌ (copie seulement) |
| Clé dans le trousseau du système | ✅ | – | ❌ (stockage du navigateur, en option) |

> [!NOTE]
> **Web + IA :** ouvrez `primosophie-ki.html` en local par double-clic. Une copie hébergée ne peut pas contacter de serveurs d’IA, car le navigateur le bloque. Pour **Ollama**, démarrez le service avec `OLLAMA_ORIGINS=*`, sinon le navigateur bloque la requête. Une clé API enregistrée est stockée non chiffrée dans le stockage du navigateur, et seulement si vous cochez la case.

## 💾 Données et paramètres

Programme de bureau : tout se trouve dans votre dossier personnel (`~`) et n’est lisible que par votre utilisateur.

| Fichier | Contenu |
|---|---|
| `.primosophie.json` | Fournisseur, modèles, thème, taille de police, valeurs des lettres, options |
| `.primosophie_favoriten.json` | Favoris |
| `.primosophie_verlauf.json` | Historique des recherches |
| `.primosophie_cache.json` | Propositions IA précédentes par souhait |

**Enregistrer la clé API :** avec la case cochée, la clé est placée dans le **trousseau du système** si `keyring` est installé et qu’un trousseau est disponible. Sinon, elle est écrite dans `.primosophie.json`. Les clés issues de variables d’environnement ne sont jamais enregistrées, et décocher la case supprime la clé enregistrée.

> [!WARNING]
> Sans trousseau, la clé est enregistrée **en clair** dans le fichier. Le libellé à côté de la case indique le cas qui s’applique.

> [!NOTE]
> **Confidentialité :** lors d’une recherche IA, le souhait, la somme cible, la tolérance, le complément, un éventuel **nom de famille** saisi et les prénoms déjà essayés avec leurs sommes sont envoyés au fournisseur choisi. Avec Ollama, tout reste en local ; sans recherche IA, rien n’est envoyé.

## 🩺 Dépannage

<details>
<summary><b>« Keine Verbindung zur API » (pas de connexion)</b></summary>

Vérifiez la connexion Internet. Avec Ollama, le service doit tourner.
</details>

<details>
<summary><b>Erreur 401 ou 403</b></summary>

La clé est fausse ou n’a pas l’autorisation d’utiliser le modèle.
</details>

<details>
<summary><b>Erreur 429 (limite atteinte)</b></summary>

Fréquent avec les modèles `:free`. Activez le changement de modèle en cas d’erreur (et cliquez d’abord sur « Modelle laden ») ou réessayez plus tard.
</details>

<details>
<summary><b>Aucun résultat</b></summary>

Essayez plus de tours, un peu de tolérance ou un souhait plus large. Une indication dans le champ « Zusatz » peut aussi aider.
</details>

<details>
<summary><b>Les symboles (★, ▲▼) s’affichent comme des carrés</b></summary>

La police du système ne contient pas le caractère. Cela n’affecte que l’affichage, pas le fonctionnement.
</details>

## 📁 Fichiers

```
primosophie.py         le programme de bureau complet
primosophie.html       version web (sans recherche IA)
primosophie-ki.html    version web avec recherche IA (à ouvrir en local)
README.md              English
README.de.md           Deutsch
README.fr.md           ce guide (Français)
README.es.md           Español
docs/                  captures d’écran pour le README
```

---

<div align="center">

© 2026 Noel Joan

</div>
