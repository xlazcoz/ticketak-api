# E9 ariketaren erregistroa

## Plana eta gauzatzea

1. `AGENTS.md` irakurri eta proiektuaren arauak jarraitu: aldaketak txikiak
   mantendu, egoera-aldaketen logika errespetatu eta datu sintetikoak erabili.
2. Endpointak lantzeko `.opencode/skills/api-endpoint/SKILL.md` gida berrerabili
   (`@api-endpoint`): eskemak, zerbitzu-geruza, ruta, probak eta dokumentazioa
   batera egiaztatzeko.
3. Etiketak ticketetan gorde, sarrerak normalizatu eta `GET /tickets` bidez
   etiketaren arabera iragaztea; ondoren proba osoa eta lint-a exekutatu.

## JSON zutabearen erabakia

`tags` Python-eko `list[str]` gisa definitu da SQLAlchemy-ren `JSON` zutabean,
`default=list` eta `nullable=False` erabilita. SQLite-rekin JSON iragazketa
konplikatu beharrean, zerbitzuak datu-baseko emaitzak hartu eta etiketa
normalizatua memorian konparatzen du. Eremua eskaeran falta bada zerrenda hutsa
da lehenetsia.

Etiketak minuskulaz eta zuriunerik gabe normalizatzen dira; bikoiztuak ordena
mantenduz kentzen dira. Gehienez bost etiketa bereizi eta 1-30 karakterekoak
onartzen dira.

## Bikoiztuen akatsa eta zuzenketa

Bikoiztutako etiketak muga aplikatu aurretik kendu behar dira: bestela, etiketa
beraren sei agerpenek bost etiketako muga gaindituko lukete, nahiz eta etiketa
bakarra izan. `normalize_tags`-en lehenik deduplikatu, gero muga egiaztatu, eta
proba bat gehitu da kasu hori babesteko.

## Egiaztapenak

- `GET /tickets?tag=noexiste` probak `200` eta `[]` egiaztatzen ditu.
- `pytest -q`: gaindituta.
- `ruff check .`: `All checks passed!`.
