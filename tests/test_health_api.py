
from contextlib import nullcontext
from unittest.mock import MagicMock


def test_health_check_database_connected(client, monkeypatch):
    connection = MagicMock()

    monkeypatch.setattr(
        "app.main.engine.connect",
        lambda: nullcontext(connection)
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected"
    }

    connection.execute.assert_called_once()

    executed_query = connection.execute.call_args.args[0]
    assert executed_query.text == "SELECT 1"


def test_health_check_database_disconnected(client, monkeypatch):
    def raise_connection_error():
        raise Exception("Database unavailable")

    monkeypatch.setattr(
        "app.main.engine.connect",
        raise_connection_error
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "detail": {
            "status": "unhealthy",
            "database": "disconnected"
        }
    }
