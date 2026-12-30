def test_create_event(client):
    response = client.post(
        "/events",
        json={"title": "Storming of the Bastille", "year": 1789},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Storming of the Bastille"
    assert response.json()["year"] == 1789

def test_list_events(client):
    client.post("/events", json={"title": "Storming of the Bastille", "year": 1789})
    response = client.get("/events")
    assert response.status_code == 200
    assert len(response.json()) ==  1 

def test_link_person_to_event(client):
    client.post("/events", json={"title": "Storming of the Bastille", "year": 1789})
    client.post("/people", json={"name": "Louis XVI"})

    response = client.post("/events/1/people/1")
    assert response.status_code == 200

    response = client.post("/events/1/people/1")
    assert response.status_code == 409

def test_update_event(client):
    client.post("/events", json={"title": "Bastille", "year": 1789})
    response = client.put("/events/1", json={"title": "Storming of the Bastille", "year": 1789})
    assert response.status_code == 200
    assert response.json()["title"] == "Storming of the Bastille"

def test_delete_linked_event(client):
    client.post("/events", json={"title": "Storming of the Bastille", "year": 1789})
    client.post("/people", json={"name": "Louis XVI"})
    client.post("/events/1/people/1")

    response = client.delete("/events/1")
    assert response.status_code == 200

    response = client.get("/events")
    assert len(response.json()) == 0