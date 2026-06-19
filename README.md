# FK-2000 Bilim Merkezi

FK-2000 ulgamy boýunça okuw / bilim merkezi programmasy: dokumentlere esaslanýan AI gözleg (RAG), zona poraženiýa 3D/2D wizualizator, terjime we test (quiz) gurallary.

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
