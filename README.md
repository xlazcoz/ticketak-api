# ticketak-api

Laguntza-txartelen kudeaketarako API didaktikoa: **FastAPI + SQLite + pytest**.

Proiektu hau DAW 2. mailako AA tailerrerako starter repo-a da. Baseline-ak ticketen CRUD-a, egoera-aldaketak, iragazketak eta etiketak (tags) lantzen ditu.

## Azkar hasteko

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

python -m pip install -e ".[dev]"
python seed.py --reset
uvicorn app.main:app --reload
```

- APIa: <http://127.0.0.1:8000>
- Ticketak kudeatzeko interfazea: <http://127.0.0.1:8000/>
- Dokumentazio interaktiboa: <http://127.0.0.1:8000/docs>
- Osasun-egiaztapena: <http://127.0.0.1:8000/health>

## Endpointak

| Metodoa | Bidea | Deskribapena |
|---|---|---|
| `GET` | `/` | Ticketak kudeatzeko web interfazea |
| `GET` | `/health` | Zerbitzuaren egoera |
| `POST` | `/tickets` | Ticket berria sortu (`201`) |
| `GET` | `/tickets?tag=&status=&priority=` | Ticketak zerrendatu eta iragazi |
| `GET` | `/tickets/{id}` | Ticket bat lortu (`404` ez bada) |
| `PATCH` | `/tickets/{id}` | Eremu batzuk eguneratu |
| `PATCH` | `/tickets/{id}/status` | Egoera eguneratu |
| `DELETE` | `/tickets/{id}` | Ticket-a ezabatu (`204`) |

### Adibidea

```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "title": "APIak 500 ematen du",
    "description": "Ordainketa egitean errore orokorra itzultzen da.",
    "status": "open",
    "priority": "urgent",
    "assignee": "ane",
    "tags": ["api", "bug"]
  }'
```

```bash
curl "http://127.0.0.1:8000/tickets?status=open&priority=urgent"
```

```bash
curl "http://127.0.0.1:8000/tickets?tag=BUG&status=open"
```

```bash
curl http://127.0.0.1:8000/tickets/1
```

Ticket-a existitzen ez bada, `404` kodea eta `{"detail": "Ticket ez da aurkitu"}` mezuak itzuliko dira.

## Etiketak (tags)

Ticket bakoitzak `tags` zerrenda bat du (`[]` lehenetsita).

- Gehienez **5 etiketa** ticketeko.
- Etiketa bakoitzak **1-30 karaktere** izan behar ditu.
- **Minuskulaz** normalizatzen dira eta inguruko zuriuneak kentzen zaizkie (`" Bug "` → `"bug"`).
- **Bikoiztuak deduplikatu** egiten dira, ordena mantenduz: `["bug", "BUG"]` → `["bug"]`.
- Arau hauetako bat betetzen ez bada, APIak `422` itzultzen du.

`PATCH /tickets/{id}` bidez:

- `tags` eremua **bidaltzen ez bada**, etiketak ez dira aldatzen.
- `tags` bidaltzen bada, **zerrenda osoa ordezkatzen da** (`{"tags": []}` etiketak garbitzeko).
- `{"tags": null}` → `422`.

`GET /tickets?tag=...` iragazkiak etiketa normalizatzen du (`?tag=BUG` → `bug`) eta `status` eta `priority` iragazkiekin konbina daiteke.

## Egoera-aldaketak

| Unetik | Nora | Baimenduta |
|---|---|---|
| `open` | `in_progress` | Bai |
| `open` | `closed` | Bai (`/tickets/{id}/status` bidez) |
| `in_progress` | `blocked` | Bai |
| `in_progress` | `closed` | Bai |
| `blocked` | `in_progress` | Bai |
| `closed` | `open` | Bai (berriz ireki) |
| Besteak | | Ez (`422`) |

Egoera bera ezartzea ez da errorea.

## Proiektuaren egitura

```
ticketak-api/
├── app/
│   ├── main.py        # FastAPI aplikazioa
│   ├── models.py      # SQLAlchemy modeloak
│   ├── schemas.py     # Pydantic eskemak
│   ├── services.py    # negozio-logika
│   └── db.py          # datu-basearen konexioa
├── tests/
│   ├── conftest.py
│   ├── test_tickets.py
│   ├── test_get_ticket.py
│   ├── test_tags.py
│   └── test_services.py
├── seed.py
├── AGENTS.md
└── pyproject.toml
```

## Probak

```bash
pytest -q
```

Proba bakoitzak SQLite memoria-barneko datu-basea erabiltzen du; ez du `tickets.db` fitxategia ukitzen.

## Datu sintetikoak

```bash
python seed.py          # datuak txertatu (lehendik badaude, ez du ezer egiten)
python seed.py --reset  # datu-basea ezabatu eta berriz sortu
```

## Oharrak

- Etiketak (`tags`) baseline honetan sartuta daude: `python seed.py --reset` exekutatu lehendik dagoen `tickets.db` fitxategia egokitzeko.
- Datu guztiak sintetikoak dira. Ez erabili bezero errealen daturik.
- `AGENTS.md` fitxategiak agentearentzako arauak ditu.
