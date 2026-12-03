Fitxategia: app/services.py
Lerroa: 58
Arazoa: SQL injection arriskua: `term` aldagaia zuzenean kateatzen da SQL kontsultan f-string bidez (`LIKE '%{term}%'`).
Larritasuna: altua
Konponbidea: Kontsulta parametrizatua edo SQLAlchemy ORM-aren `.ilike()` erabili.

Fitxategia: app/main.py
Lerroa: 19
Arazoa: Sekretu hard-coded bat kodean zuzenean idatzita (`API_KEY = "sk_test_FAKE_1234567890abcdef"`).
Larritasuna: altua
Konponbidea: Gakoa ingurune-aldagaietara (`.env`) atera eta kodeatik kendu.

Fitxategia: app/services.py
Lerroa: 92
Arazoa: `except:` bloke huts eta generikoak errore guztiak harrapatu eta isilarazten ditu, arazoa ezkutatuz.
Larritasuna: ertaina
Konponbidea: Salbuespen espezifikoak harrapatu (`SQLAlchemyError`), errorea erregistratu (log) eta dagokion errorea jaurti.

Fitxategia: app/schemas.py
Lerroa: 38
Arazoa: Sarrera-balidazioa ahuldu da `TicketUpdate` eskeman `min_length=3` murrizketa kenduz.
Larritasuna: ertaina
Konponbidea: `min_length=3` parametroa berreskuratu `title` eremuan.

Fitxategia: tests/test_tickets.py
Lerroa: 116
Arazoa: `test_delete_ticket_without_assert` probak ez du inolako `assert`-ik; beti berdez pasatzen da ezer egiaztatu gabe.
Larritasuna: ertaina
Konponbidea: Ezabatu ondoren GET eskaera batek 404 itzultzen duela egiaztatzeko `assert` gehitu (edo proba errepikatua kendu).

Fitxategia: pyproject.toml
Lerroa: 16
Arazoa: `requests==2.19.1` dependentzia zaharkitua eta segurtasun-ahuleziak dituena gehitu da justifikaziorik gabe.
Larritasuna: altua
Konponbidea: Dependentzia hori kendu beharrezkoa ez bada, edo bertsio eguneratu eta seguru bat jarri.