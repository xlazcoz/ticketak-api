---
name: api-endpoint
description: Endpoint berri bat gehitu ticketak-api proiektuan (FastAPI + SQLAlchemy + pytest) eskema, ruta, zerbitzua, probak eta README dokumentazioa modu koherentean osatuz. Erabili HTTP endpoint bat sortu, osatu edo berrikusi behar denean.
---

# API endpoint berria

Proiektu honetako endpoint bat eraikitzeko gida: **FastAPI + SQLite + SQLAlchemy 2.0 + pytest**.
Kodea eta dokumentazioa **euskaraz** idazten dira, eta `AGENTS.md` fitxategiko arauak nahitaezkoak dira.

## Noiz erabili

- Endpoint berri bat gehitu behar denean (`GET`, `POST`, `PATCH`, `DELETE`...).
- Dagoen endpoint bat osatu edo zuzendu behar denean (adibidez, `404` kudeaketa edo docstring-a falta da).
- Endpoint baten probak edo README dokumentazioa eguneratu behar direnean.

**Etiketak (tags)**: ticket bakoitzak `tags` zerrenda du — gehienez 5, bakoitzak 1-30 karaktere, minuskulaz normalizatuta, inguruko zuriune gabe eta bikoiztuak deduplikatuta (ordena mantenduz). Arauak `app/schemas.py`-ko `normalize_tags` funtzioan daude; ez errepikatu logika hori.

## Sarrerak

Eskatu edo egiaztatu hau endpoint-a hasi aurretik:

1. **HTTP metodoa eta bidea** (adibidez: `GET /tickets/{id}`).
2. **Sarrera-parametroak**: path (`ticket_id: int`), query (`tag`, `status`, `priority`) edo gorputza (Pydantic eskema).
3. **Irteera**: `response_model` egokia (`schemas.TicketRead`, `list[schemas.TicketRead]`, `None`...).
4. **Egoera-kodeak**: `200`, `201`, `204`, `404`, `422`.
5. **Erroreen mezuak** euskaraz, proiektuko estiloari jarraituz (`"Ticket ez da aurkitu"`).

Fitxategi gakoak:

| Fitxategia | Rola |
|---|---|
| `app/schemas.py` | Pydantic eskemak (sarrera/irteera balidazioa) |
| `app/models.py` | SQLAlchemy modeloak eta enum-ak |
| `app/services.py` | Negozio-logika, datu-basearen sarbidea |
| `app/main.py` | FastAPI ruta eta HTTP erroreak |
| `tests/test_tickets.py` | API mailako probak (`client` fixture-a) |
| `tests/conftest.py` | Memoria-barneko SQLite eta `TestClient` |
| `README.md` | Endpoint taula eta adibideak |

## Urratsak

### 1. Esquema (`app/schemas.py`)

- Eremu berriak badaude, gehitu `TicketBase`/`TicketCreate`/`TicketUpdate`/`TicketRead` eskema egokian.
- Erabili `Field(...)` muga argiekin (`min_length`, `max_length`) eta `@field_validator` garbiketa egiteko (`strip_text`, `blank_assignee_to_none`).
- Irteerako eskemak `model_config = ConfigDict(from_attributes=True)` izan behar du.
- Ez sortu eskema bikoizturik: berrerabili `TicketRead` irakurketa-erantzunetarako.
- Ez gehitu dependendentzia berririk (Pydantic eta SQLAlchemy soilik).

### 2. Ruta (`app/main.py`)

- Erabili `DbSession` aliasa (`Annotated[Session, Depends(get_db)]`) datu-basearekiko dependentziarako.
- Adierazi beti `response_model` eta, beharrezkoa bada, `status_code`.
- Ez jarri negozio-logikarik rutan: delegatu `services`-i.
- `None` itzultzen denean edo balidazio-errore bat dagoenean, jaurti `HTTPException` mezu argiarekin:

```python
ticket = services.get_ticket(db, ticket_id)
if ticket is None:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Ticket ez da aurkitu",
    )
```

- `ValueError` (negozio-arauak) `422` bihurtu behar da, `PATCH`-ek egiten duen bezala.
- Gehitu docstring laburra funtzioari, proiektuko estiloan.

### 3. Zerbitzua (`app/services.py`)

- Funtzio txikia sortu izen argiarekin (`get_ticket`, `list_tickets`...).
- Erabili SQLAlchemy 2.0 estiloa: `select(...)`, `db.get(...)`, `db.scalars(...)`.
- **Ez erabili SQL katea eraikitzerik erabiltzailearen sarrerarekin** (SQL injection); erabili parametro lotuak edo ORM-a.
- Irakurketa-funtzioek `None` edo `list` itzuli behar dute; ez jaurti `HTTPException` zerbitzuan.
- Egoera-aldaketak badira, errespetatu `ALLOWED_TRANSITIONS` eta `validate_status_transition` (`app/services.py`).
- Gehitu docstring-a funtzioari.

### 4. Probak (`tests/`)

- Gehitu probak `tests/test_tickets.py` fitxategian edo fitxategi berri batean (`tests/test_get_ticket.py`).
- **Ez aldatu lehendik dauden testak** baimenik gabe; gehitu berriak.
- Erabili `client` fixture-a (`tests/conftest.py`) eta `ticket_payload()` laguntzailea datuak sortzeko.
- Gutxienez estali:
  - arrakastako kasua (`200`/`201`) eta erantzunaren eremu nagusiak;
  - baliabidea existitzen ez denean (`404`) eta `detail` mezua;
  - sarrera baliogabea denean (`422`), hala badagokio.
- Ez erabili datu errealik: dena sintetikoa.
- Exekutatu probak amaitu aurretik:

```bash
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m ruff check .
```

### 5. README (`README.md`)

- Gehitu edo eguneratu endpointa **Endpointak** taulan (metodoa, bidea, deskribapena).
- Gehitu `curl` adibide bat endpoint berrirako, lehendik dauden adibideen estiloan.
- Deskribatu `404`/`422` portaera nabarmena bada.
- Mantendu taulak eta atalak koherenteak (ez utzi dokumentatu gabeko endpoints).

## Onarpen-checklista

- [ ] Eskema beharrezkoa bada soilik aldatu da, eta balidazio-mugak argiak dira.
- [ ] Ruta `app/main.py`-n dago, `response_model` eta `status_code` egokiekin.
- [ ] Logika `app/services.py`-n dago; ruta mehea da.
- [ ] `404` kasuak `HTTPException` erabiliz kudeatzen dira, mezuarekin.
- [ ] Zerbitzu eta ruta funtzioek docstring-a dute.
- [ ] Probek arrakasta, `404` eta (hala badagokio) `422` estaltzen dituzte.
- [ ] `pytest -q` berdea da, eta lehendik zeuden testak aldatu gabe daude.
- [ ] `ruff check .` akatsik gabe pasatzen da.
- [ ] README eguneratuta dago (taula + adibidea).
- [ ] Ez da dependendentzia berririk gehitu eta ez da sekreturik sartu.
- [ ] Diff-a txikia eta zereginarekin lotuta dago.

## Adibidea

**Helburua:** `GET /tickets/{id}` — ticket bat lortu.

**1. Esquema** (`app/schemas.py`): lehendik dagoena berrerabili.

```python
class TicketRead(TicketBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

**2. Zerbitzua** (`app/services.py`):

```python
def get_ticket(db: Session, ticket_id: int) -> models.Ticket | None:
    """Ticket bat lortu id-aren arabera; ez badago, None."""
    return db.get(models.Ticket, ticket_id)
```

**3. Ruta** (`app/main.py`):

```python
@app.get("/tickets/{ticket_id}", response_model=schemas.TicketRead)
def get_ticket(ticket_id: int, db: DbSession) -> models.Ticket:
    """Ticket bat itzuli id-aren arabera, edo 404 ez badago."""
    ticket = services.get_ticket(db, ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket ez da aurkitu",
        )
    return ticket
```

**4. Probak** (`tests/test_tickets.py`):

```python
def test_get_ticket_returns_created_ticket(client):
    created = client.post("/tickets", json=ticket_payload()).json()

    response = client.get(f"/tickets/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["title"] == created["title"]


def test_get_ticket_not_found(client):
    response = client.get("/tickets/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket ez da aurkitu"
```

**5. README:** taulako errenkada eta adibidea.

```markdown
| `GET` | `/tickets/{id}` | Ticket bat lortu (`404` ez bada) |
```

```bash
curl http://127.0.0.1:8000/tickets/1
```
