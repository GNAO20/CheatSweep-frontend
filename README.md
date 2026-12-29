# CheatSweep-frontend

> © 2026 **Akanetendo** · Todos los derechos reservados.

Web pública de **CheatSweep**, el escáner anti-cheat de **solo lectura** y **multi-juego** para
la PC del jugador: cubre CS 1.6, CS:S, CS:GO, CS2, GTA V (y FiveM), Minecraft, Roblox y
**cualquier juego** que corra desde una carpeta de juegos (Steam, Epic, Rockstar, GOG,
Battle.net, Ubisoft o una carpeta "Games"). Detecta mod menus de GTA V/FiveM, ejecutores de
exploits de Roblox, cheats de shooters (CoD, Apex, PUBG, Rust), trucos de hardware (KMBox,
Makcu, Ferrum, Cronus) y drivers vulnerables. Acá vive el **Centro de reportes** (cada informe de escaneo queda guardado y se
puede buscar) y el **paquete de plugins de servidor** para que un servidor de juego pida —o
exija— un escaneo al programa que corre en la PC del jugador.

Es un sitio **estático** (HTML/CSS/JS, sin build) publicado con **GitHub Pages** en
<https://gnao20.github.io/CheatSweep-frontend/>. Habla con la **API** auto-hospedada en
<https://cheatsweep.duckdns.org>. El programa de escritorio y la API viven en el repo
[`scaner-cs-1.6-CheatSweep-0.0.1.4`](https://github.com/GNAO20/scaner-cs-1.6-CheatSweep-0.0.1.4).

## Web oficial

**[SentinelBan](https://sentinelban.duckdns.org/)** — la web y el panel de tu comunidad:
anticheat para servidores de CS 1.6 con agente en el servidor, panel web y app Android.

---

## Qué incluye

- **Centro de reportes** (`index.html`): buscador de jugadores/informes, una página por
  reporte (`#/report/NUMERO`), tarjetas de resumen y el catálogo de firmas.
- **Zona privada de la comunidad**: se entra con la cuenta de **[SentinelBan](https://sentinelban.duckdns.org/)** y muestra el
  plan, los servidores y qué funciones de CheatSweep están habilitadas (con el plan al día
  la protección se enciende; si vence, se bloquea).
- **Panel de admin**: revisar hallazgos (*Es hack* / *Falso positivo*), ocultar reportes y
  gestionar los jugadores y servidores que alquilan la administración.
- **Firmas**: `signatures.json` (la base que trae el programa) y `firmas_comunidad.json`
  (reglas que suma la comunidad por *pull request*, sin tocar el código).
- **`update.json`**: manifiesto de **auto-actualización** del programa de escritorio
  (versión, URL y hash SHA-256 del instalador). El `.exe` lo lee para saber si hay versión nueva.
- **`plugin-server/`**: el paquete de plugins de servidor **ya compilado**, listo para
  entregar a quien alquila la administración (ver abajo).

---

## Paquete de plugins de servidor (`plugin-server/`)

Deja que el **servidor de juego** le **pida** un escaneo al programa CheatSweep que corre en
la PC del jugador y, si se configura, que **exija el "sello de escaneo"**: sin un escaneo
reciente y limpio, lo echa. El plugin **no toca la PC del jugador** (eso es imposible desde
un servidor de juego): solo habla con la API usando la **llave de servidor** (`srv_...`), la
misma que entrega el panel.

Además **avisa en el chat** quién tiene CheatSweep **al entrar** cada jugador (`announce`) y
cualquiera puede escribir **`/anticheat`** (o `!anticheat`) para ver el estado de **todos** los
conectados. Los dos son **solo informativos** (nunca sancionan) y distinguen si el jugador
tiene el **programa registrado** en la nube y si su **escaneo es reciente y limpio** en ese
servidor — así se puede avisar quién tiene el escáner aunque todavía **no** se exija el sello.

```
plugin-server/
├── cs16/cheatsweep.amxx            # CS 1.6 (AMX Mod X) - ya compilado
├── cs2/dotnet8/CheatSweep.dll      # CS 2 (CounterStrikeSharp, .NET 8)
├── cs2/dotnet10/CheatSweep.dll     # CS 2 (CounterStrikeSharp, .NET 10)
├── cheatsweep_bridge.py            # puente HTTPS para CS 1.6 (solo si hace falta)
├── CheatSweep-plugin-server.zip    # el mismo paquete comprimido
└── LEEME.txt                       # instalación paso a paso
```

- **CS 1.6 (AMX Mod X)**: copiar `cheatsweep.amxx` a `addons/amxmodx/plugins/` y agregarlo a
  `plugins.ini`; se genera `cheatsweep.cfg` (API, `cs_server_key`, `enforce`, `announce`,
  `max_age`, `grace` y un permiso por acción). Comandos: `amx_scan`, `amx_cs_check`,
  `amx_cs_enforce`, `amx_anticheat`, `/scan`, `/scanme` y `/anticheat`.
- **CS 2 (CounterStrikeSharp)**: copiar la DLL según tu versión de CSSharp (`dotnet8` o
  `dotnet10`); se genera `CheatSweep.json` con permisos por acción. Comandos: `!scan`,
  `!scanme`, `css_scan`, `css_cscheck`, `css_csenforce` y `!anticheat` / `css_anticheat`.
- **HTTPS en CS 1.6**: los sockets de AMX Mod X **no hacen TLS**; si tu API es HTTPS, corré
  `cheatsweep_bridge.py` junto al servidor y apuntá `cs_api_host` a `127.0.0.1`. En CS 2 **no**
  hace falta el puente: C# hace HTTPS directo.

El detalle completo (jerarquía de permisos, cómo verificar que funciona, endpoints y
límites) está en [`plugin-server/LEEME.txt`](plugin-server/LEEME.txt).

---

## Publicar

Es estático: alcanza con subir los archivos a la rama `main`; GitHub Pages sirve
`index.html` en <https://gnao20.github.io/CheatSweep-frontend/>. El workflow
`.github/workflows/keepalive.yml` pega a `/api/health` cada 10 minutos como chequeo externo.

El programa de escritorio y su `update.json` los publica el repo del escáner: compila el
`.exe`, arma el instalador (Inno Setup) y actualiza `update.json` acá.

---

## Licencia

Software **propietario** de **Akanetendo** (© 2026-2035, todos los derechos reservados). No es
software libre ni de código abierto. Ver [`LICENSE`](LICENSE).
