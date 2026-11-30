"""E3 — Ticketen bilaketa: testak lehenago."""


def test_bilaketa_tituluan_egiten_du(client):
    client.post("/tickets", json={"title": "Ordainketa ez da egiten"})
    client.post("/tickets", json={"title": "Saioa hasteko errorea"})

    response = client.get("/tickets?q=ordainketa")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa ez da egiten"]


def test_bilaketa_deskribapenean_ere_egiten_du(client):
    client.post(
        "/tickets",
        json={"title": "Errore orokorra", "description": "Pasahitzak ez du funtzionatzen"},
    )
    client.post(
        "/tickets",
        json={"title": "Beste bat", "description": "Dena ondo dabil"},
    )

    response = client.get("/tickets?q=pasahitzak")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Errore orokorra"]


def test_bilaketa_emaitzarik_gabea(client):
    client.post("/tickets", json={"title": "Ordainketa errorea"})

    response = client.get("/tickets?q=ezdagoena")

    assert response.status_code == 200
    assert response.json() == []


def test_bilaketa_q_hutsa_dena_itzultzen_du(client):
    client.post("/tickets", json={"title": "Lehenengoa"})
    client.post("/tickets", json={"title": "Bigarrena"})

    response = client.get("/tickets?q=")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Lehenengoa", "Bigarrena"]


def test_bilaketa_zuriune_soilik_dena_itzultzen_du(client):
    client.post("/tickets", json={"title": "Lehenengoa"})
    client.post("/tickets", json={"title": "Bigarrena"})

    response = client.get("/tickets?q=   ")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Lehenengoa", "Bigarrena"]


def test_bilaketa_zuriuneak_kentzen_ditu(client):
    client.post("/tickets", json={"title": "Ordainketa errorea"})
    client.post("/tickets", json={"title": "Saioa hasi"})

    response = client.get("/tickets?q=   ordainketa  ")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ordainketa errorea"]


def test_bilaketa_status_iragazkiarekin_konbinatzen_da(client):
    t1 = client.post("/tickets", json={"title": "Ordainketa irekia"}).json()
    t2 = client.post("/tickets", json={"title": "Ordainketa itxia"}).json()
    client.patch(f"/tickets/{t2['id']}/status", json={"status": "closed"})

    response = client.get("/tickets?q=ordainketa&status=open")

    assert response.status_code == 200
    assert [t["id"] for t in response.json()] == [t1["id"]]


def test_bilaketa_portzentua_literala_da(client):
    client.post("/tickets", json={"title": "Deskontua %100 da"})
    client.post("/tickets", json={"title": "1000 ordainduta"})

    response = client.get("/tickets", params={"q": "100%"})

    assert response.status_code == 200
    assert response.json() == []


def test_bilaketa_azpimarra_literala_da(client):
    client.post("/tickets", json={"title": "Fitxategia ticket_a da"})
    client.post("/tickets", json={"title": "Fitxategia ticketXa da"})

    response = client.get("/tickets?q=ticket_a")

    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Fitxategia ticket_a da"]