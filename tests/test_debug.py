def test_etag(client):
    response = client.get("/debug/etag", params={"text": "hello"})
    assert response.status_code == 200
    assert response.json() == {"etag": "5d41402abc4b2a76b9719d911017c592"}


def test_dangerous_routes_are_gone(client):
    assert client.get("/debug/ping", params={"host": "127.0.0.1"}).status_code == 404
    assert client.get("/debug/calc", params={"expression": "2+2"}).status_code == 404
    assert client.get("/debug/admin", params={"token": "x"}).status_code == 404
