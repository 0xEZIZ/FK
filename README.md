# FK-2000 Bilim Merkezi

FK-2000 ulgamy boýunça okuw / bilim merkezi programmasy: dokumentlere esaslanýan AI gözleg (RAG), ýok ediş zonasy 3D/2D wizualizator, terjime we test (quiz) gurallary.

## Gurnama

```bash
pip install -r requirements.txt
```

## Açarlar (möhüm)

API açarlary **koda ýazylmaýar** — `.env` faýlyndan okalýar. Başlamak üçin:

```bash
cp .env.example .env
```

Soňra `.env` içine öz açarlaryňy ýaz:

- `GEMINI_API_KEYS` — Gemini açarlary, otur bilen aýyrylan (rotasiýa üçin köp bolup biler)
- `GEMINI_API_KEY` — ýekeje açar talap edýän test skriptleri üçin
- `DEEPSEEK_API_KEY` — `chat.js` üçin

> `.env` faýly `.gitignore`-da — GitHub-a hiç haçan ýüklenmeýär.

## Işe goýbermek

```bash
python main.py
```

> **Möhüm:** Programma Microsoft Edge **WebView2 Runtime** talap edýär (baş sahypa, 3D
> simulýatorlar we kabina şoňa mätäç). Gurnaýjy (`FK2000-installer.iss`) ony awtomatik
> gurýar. Golýa göçürilen bolsa, tapylmasa programma habar berip ýapylýar — WebView2-ni
> Microsoft-dan mugt gurnaň: <https://go.microsoft.com/fwlink/p/?LinkId=2124701>
