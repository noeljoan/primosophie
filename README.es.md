<div align="center">

# 🔢 Primosophie

**Convierte palabras y nombres en números – y encuentra los nombres que encajan con cualquier número.**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-tkinter-informational)
![Dependencias](https://img.shields.io/badge/dependencias-ninguna-brightgreen)
![IA](https://img.shields.io/badge/IA-Claude%20%C2%B7%20OpenAI%20%C2%B7%20OpenRouter%20%C2%B7%20Ollama-8A2BE2)

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Español**

[Inicio rápido](#-inicio-rápido) · [Funciones](#-funciones) · [Búsqueda con IA](#-búsqueda-de-nombres-con-ia) · [Versión web](#-versión-web) · [Datos](#-datos-y-ajustes) · [Ayuda](#-solución-de-problemas)

<img src="docs/screenshot-hell.png" width="49%" alt="Primosophie, tema claro"> <img src="docs/screenshot-dunkel.png" width="49%" alt="Primosophie, tema oscuro">

</div>

> [!NOTE]
> La interfaz de la aplicación está actualmente en alemán; este README está disponible en cuatro idiomas.

---

## ✨ Funciones

| | |
|---|---|
| 🧮 **Calcular** | Valor, factores primos, suma de cifras y palabras con el mismo valor |
| 🔎 **Número → palabras** | Palabras que coinciden con un número, opcionalmente con tolerancia |
| 👶 **Encontrar nombres** | En listas o con **IA** para una suma objetivo, opcionalmente con apellido |
| 📋 **Comprobar listas** | Muchas entradas a la vez, también desde un archivo |
| ⭐ **Favoritos** | Doble clic para marcar, guardados de forma permanente |
| 📤 **Exportar** | CSV (Excel) y TXT, copiar al portapapeles |
| 🌙 **Comodidad** | Modo oscuro, tamaño de letra, valores de letras a elegir |
| 🔐 **Claves** | Clave API guardada opcionalmente en el llavero del sistema |
| 🌐 **Web** | También disponible como una única página HTML |

## 🚀 Inicio rápido

```bash
python3 primosophie.py
```

- **Python 3.8+** con tkinter (normalmente incluido en Windows y macOS; Linux: `sudo apt install python3-tk`)
- **No hacen falta más paquetes.** Opcional: `pip install keyring` para guardar la clave de forma segura.

## 🧮 Cómo se calcula

Cada letra tiene un valor fijo: **A = 1**, después los números primos.

| A | B | C | D | E | F | G | H | I | J | K | L | M |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 2 | 3 | 5 | 7 | 11 | 13 | 17 | 19 | 23 | 29 | 31 | 37 |

| N | O | P | Q | R | S | T | U | V | W | X | Y | Z |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 41 | 43 | 47 | 53 | 59 | 61 | 67 | 71 | 73 | 79 | 83 | 89 | 97 |

El valor de una palabra es la suma de sus letras:

```
Anna = A(1) + N(41) + N(41) + A(1) = 84
Anna Maria = 84 + 117 = 201 = 3 × 67
```

Las diéresis se resuelven (ä → ae, ö → oe, ü → ue, ß → ss); se puede desactivar (entonces ä → a, etc.). En «Buchstabenwerte», arriba en la ventana, hay otros dos sistemas: **A=1 … Z=26** y **pitagórico (1–9)**. Al cambiar, se borran los resultados mostrados porque sus sumas ya no coinciden.

## 🗂 Las pestañas

| Pestaña | Qué hace |
|---|---|
| **Wort berechnen** (calcular palabra) | Desglose por letras, suma, ¿primo?, factores primos, suma de cifras, palabras con el mismo valor |
| **Zahl → Wörter** (número → palabras) | Palabras de la lista integrada o de la tuya que coinciden con un número (± tolerancia) |
| **Namen vorschlagen** (proponer nombres) | Suma objetivo, tolerancia, apellido, letra inicial, género; búsqueda en listas o con IA |
| **Liste prüfen** (comprobar lista) | Una entrada por línea (también separadas por `;` o `,`), opcionalmente con suma objetivo y desviación |
| **Vergleich** (comparación) | Dos palabras: diferencia, máximo común divisor, factores primos comunes |
| **Favoriten** (favoritos) | Todas las entradas marcadas con ★ |

**Tus propias listas:** cárgalas con «Wortliste laden …» o «Eigene Namensliste …»: archivo de texto, una entrada por línea (el texto después de un `;` o tabulador se ignora).

### Tablas de resultados

Iguales en todas partes: **haz clic en el encabezado de una columna** para ordenar, **filtro** sobre los resultados, **doble clic** para marcar un favorito, **copiar** y **exportar** (CSV con punto y coma para Excel, o TXT).

## 🤖 Búsqueda de nombres con IA

La IA **solo propone candidatos**; todos los cálculos los hace el programa. Tras cada ronda, la IA recibe las sumas reales y puede afinar sus propuestas.

```mermaid
flowchart LR
    A[Deseo y suma objetivo] --> B[La IA propone nombres]
    B --> C[El programa calcula las sumas]
    C --> D{¿Aciertos?}
    D -- sí --> E[Se muestran en la tabla]
    D -- respuesta con las sumas reales --> B
```

**Cómo hacerlo:** pestaña «Namen vorschlagen» → ajustar la suma objetivo → escribir un **deseo** (p. ej. «nombres femeninos franceses con el significado de fuerza») → elegir proveedor y modelo → **Mit KI suchen**.

### Proveedores

| Proveedor | Coste | Clave (variable de entorno) |
|---|---|---|
| **Claude** (Anthropic) | de pago | `ANTHROPIC_API_KEY` |
| **OpenAI** | de pago | `OPENAI_API_KEY` |
| **OpenRouter (free)** | gratis (modelos `:free`, con límites) | `OPENROUTER_API_KEY` |
| **Ollama (local)** | gratis, se ejecuta en tu propio ordenador | no hace falta |

<details>
<summary><b>🆓 Empezar gratis: OpenRouter</b></summary>

1. Crea una cuenta gratuita en [openrouter.ai](https://openrouter.ai) y genera una clave API.
2. En la aplicación, elige el proveedor **OpenRouter (free)** e introduce la clave.
3. Pulsa **Modelle laden**: solo aparecen modelos que terminan en `:free`.
4. Elige un modelo y busca.

La oferta de modelos gratuitos cambia a menudo; el modelo de ejemplo predefinido puede haber desaparecido. Tras cargar la lista también hay modelos de reserva para el cambio automático.
</details>

<details>
<summary><b>💻 Totalmente local: Ollama</b></summary>

1. Instala e inicia Ollama.
2. Descarga un modelo, p. ej. `ollama pull llama3.1`.
3. En la aplicación elige **Ollama (lokal)**; deja vacío el campo de la clave.

Todo se queda en tu ordenador y no cuesta nada.
</details>

### Práctico durante la búsqueda

| | |
|---|---|
| ⏹ **Cancelar** | Se detiene al instante; los aciertos de las rondas terminadas se conservan |
| 📶 **Progreso** | Barra por ronda, con una indicación del número máximo de solicitudes |
| 🔁 **Cambio de modelo** | Ante un límite, una caída, un tiempo de espera agotado o una respuesta inutilizable, el programa prueba automáticamente otros modelos (OpenRouter/Ollama). Con una clave incorrecta no cambia. |
| 🧠 **Caché** | Las propuestas anteriores para el mismo deseo se comprueban al instante con una nueva suma objetivo, sin solicitud |
| ✍️ **Extra** | Texto libre para la IA, p. ej. «solo nombres poco comunes» |
| 🕘 **Historial** | Las últimas 50 búsquedas, para reutilizar o repetir |

> [!TIP]
> Los modelos gratuitos pequeños a veces siguen mal el formato de respuesta pedido. Prueba otro modelo o más rondas.

## 🌐 Versión web

Además del programa de escritorio hay dos versiones web de un solo archivo. Funcionan en cualquier navegador y no hay que instalar nada.

| Función | Escritorio `primosophie.py` | Web `primosophie.html` | Web + IA `primosophie-ki.html` |
|---|:-:|:-:|:-:|
| Calcular, número → palabras, nombres desde listas, comprobar listas, comparar | ✅ | ✅ | ✅ |
| Favoritos, modo oscuro, sistemas de letras | ✅ | ✅ | ✅ |
| Búsqueda con IA con cancelación y cambio de modelo | ✅ | ❌ | ✅ |
| Caché e historial | ✅ | ❌ | ❌ |
| Exportación CSV/TXT | ✅ | ❌ (solo copiar) | ❌ (solo copiar) |
| Clave en el llavero del sistema | ✅ | – | ❌ (almacenamiento del navegador, opcional) |

> [!NOTE]
> **Web + IA:** abre `primosophie-ki.html` en local con doble clic. Una copia alojada en un servidor no puede contactar con servidores de IA, porque el navegador lo bloquea. Para **Ollama**, inicia el servicio con `OLLAMA_ORIGINS=*`; de lo contrario el navegador bloquea la solicitud. Una clave API guardada queda sin cifrar en el almacenamiento del navegador y solo si marcas la casilla.

## 💾 Datos y ajustes

Programa de escritorio: todo se guarda en tu carpeta personal (`~`) y solo lo puede leer tu usuario.

| Archivo | Contenido |
|---|---|
| `.primosophie.json` | Proveedor, modelos, tema, tamaño de letra, valores de letras, opciones |
| `.primosophie_favoriten.json` | Favoritos |
| `.primosophie_verlauf.json` | Historial de búsquedas |
| `.primosophie_cache.json` | Propuestas anteriores de la IA por deseo |

**Guardar la clave API:** con la casilla marcada, la clave va al **llavero del sistema** si `keyring` está instalado y hay un llavero disponible. En caso contrario se escribe en `.primosophie.json`. Las claves de variables de entorno nunca se guardan, y al desmarcar la casilla se elimina la clave guardada.

> [!WARNING]
> Sin llavero, la clave se guarda **sin cifrar** en el archivo. La etiqueta junto a la casilla indica qué caso se aplica.

> [!NOTE]
> **Privacidad:** en una búsqueda con IA se envían al proveedor elegido el deseo, la suma objetivo, la tolerancia, el texto extra, un **apellido** si lo has introducido y los nombres probados hasta ahora con sus sumas. Con Ollama todo queda en local; sin búsqueda con IA no se envía nada.

## 🩺 Solución de problemas

<details>
<summary><b>«Keine Verbindung zur API» (sin conexión)</b></summary>

Comprueba tu conexión a Internet. Con Ollama, el servicio debe estar en marcha.
</details>

<details>
<summary><b>Error 401 o 403</b></summary>

La clave es incorrecta o no tiene permiso para usar el modelo.
</details>

<details>
<summary><b>Error 429 (límite alcanzado)</b></summary>

Frecuente con modelos `:free`. Activa el cambio a otro modelo en caso de error (y pulsa antes «Modelle laden») o inténtalo más tarde.
</details>

<details>
<summary><b>Sin resultados</b></summary>

Prueba más rondas, algo de tolerancia o un deseo más amplio. Una indicación en el campo «Zusatz» también puede ayudar.
</details>

<details>
<summary><b>Los símbolos (★, ▲▼) aparecen como cuadrados</b></summary>

A la fuente del sistema le falta el carácter. Solo afecta a la visualización, no al funcionamiento.
</details>

## 📁 Archivos

```
primosophie.py         el programa de escritorio completo
primosophie.html       versión web (sin búsqueda con IA)
primosophie-ki.html    versión web con búsqueda con IA (abrir en local)
README.md              English
README.de.md           Deutsch
README.fr.md           Français
README.es.md           esta guía (Español)
docs/                  capturas de pantalla para el README
```

---

<div align="center">

© 2026 Noel Joan

</div>
