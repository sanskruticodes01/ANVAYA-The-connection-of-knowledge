def test_update_person(client):
    created = client.post("/people", json={"name": "Louis"})
    person_id = created.json()["id"]
    response = client.put(f"/people/{person_id}", json={"name": "Louis XVI"})
    assert response.status_code == 200
    assert response.json()["name"] == "Louis XVI"

def test_delete_person(client):
    event = client.post("/events", json={"title": "Test event"}).json()
    person = client.post("/people", json={"name": "Louis"}).json()
    client.post(f"/events/{event['id']}/people/{person['id']}")

    response = client.delete(f"/people/{person['id']}")

    assert response.status_code == 200
    assert client.get("/people").json() == []