from threading import Thread
from unittest.mock import MagicMock

import pytest
from flask import Flask, jsonify
from werkzeug.serving import make_server

from services.expenses import app as expenses_app
from services.expenses import service


@pytest.fixture
def trips_stub():
    trips_app = Flask("trips_stub")

    @trips_app.get("/trips/<int:trip_id>")
    def get_trip(trip_id):
        if trip_id == 42:
            return jsonify({"trip": {"id": 42}}), 200

        return jsonify({"error": "Trip does not exist"}), 404

    server = make_server("127.0.0.1", 0, trips_app)
    thread = Thread(target=server.serve_forever)
    thread.start()

    yield f"http://127.0.0.1:{server.server_port}"

    server.shutdown()
    thread.join()


def test_create_expense_with_real_trips_http_request(
    trips_stub, monkeypatch
):
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.fetchone.return_value = (101,)

    monkeypatch.setenv("TRIPS_URL", trips_stub)
    monkeypatch.setattr(service, "get_connection", lambda: connection)

    client = expenses_app.app.test_client()

    response = client.post(
        "/expenses",
        json={
            "trip_id": 42,
            "description": "Dinner in Madrid",
            "amount": 25.50,
            "category": "Food",
        },
    )

    assert response.status_code == 201
    assert response.json["expense"]["id"] == 101
    assert response.json["expense"]["trip_id"] == 42

    connection.commit.assert_called_once()
    connection.close.assert_called_once()
