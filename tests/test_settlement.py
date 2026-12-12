import os

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

PARTICIPANTS = ("Dev", "Rhea", "Asha")


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", os.path.join(tmp_path, "test.db"))
    return TestClient(create_app())


def make_group(client, participants=PARTICIPANTS, name="Friday"):
    body = {"name": name, "participants": list(participants)}
    return client.post("/groups", json=body).json()["id"]


def pay(client, group_id, payer, amount, participants=None):
    body = {"payer": payer, "amount": amount, "description": "dinner"}
    if participants is not None:
        body["participants"] = participants
    return client.post(f"/groups/{group_id}/expenses", json=body)


def transfers(client, group_id):
    return client.get(f"/groups/{group_id}/settlement").json()["transfers"]


def test_leftover_rupee_goes_to_earliest_name(client):
    group_id = make_group(client)
    assert pay(client, group_id, "Asha", "100.00", ["Dev", "Rhea", "Asha"]).status_code == 201
    assert transfers(client, group_id) == [
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]


def test_payer_only_expense_creates_no_transfer(client):
    group_id = make_group(client)
    pay(client, group_id, "Asha", "50.00", ["Asha"])
    assert transfers(client, group_id) == []


def test_missing_participants_splits_across_whole_group(client):
    group_id = make_group(client, ["Asha", "Dev"])
    response = pay(client, group_id, "Asha", "50.00")
    assert response.json()["participants"] == ["Asha", "Dev"]
    assert transfers(client, group_id) == [{"from": "Dev", "to": "Asha", "amount": "25.00"}]


def test_apostrophe_name_is_stored_and_settled(client):
    group_id = make_group(client, ["O'Brien", "Dev"])
    assert pay(client, group_id, "O'Brien", "10.00").status_code == 201
    assert transfers(client, group_id) == [{"from": "Dev", "to": "O'Brien", "amount": "5.00"}]


def test_get_group_returns_name_and_participants(client):
    group_id = make_group(client, ["Asha", "Dev"], name="Trip")
    body = client.get(f"/groups/{group_id}").json()
    assert body == {"id": group_id, "name": "Trip", "participants": ["Asha", "Dev"]}


def test_summary_lists_transfers(client):
    group_id = make_group(client)
    pay(client, group_id, "Asha", "100.00", ["Dev", "Rhea", "Asha"])
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday | Dev pays Asha Rs 34.00 | Rhea pays Asha Rs 33.00"


def test_summary_says_settled_when_no_transfers(client):
    group_id = make_group(client)
    pay(client, group_id, "Asha", "50.00", ["Asha"])
    assert client.get(f"/groups/{group_id}/summary").json()["summary"] == "Friday is settled"


def test_summary_uses_currency_from_env(client, monkeypatch):
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    group_id = make_group(client, ["Asha", "Dev"])
    pay(client, group_id, "Asha", "10.00")
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Friday | Dev pays Asha INR 5.00"


@pytest.mark.parametrize(
    "participants",
    ["Asha", [], ["Asha", "Asha"], [1], ["Asha", ""]],
)
def test_group_with_bad_participants_is_refused(client, participants):
    response = client.post("/groups", json={"name": "Trip", "participants": participants})
    assert response.status_code == 400


def test_group_without_name_is_refused(client):
    response = client.post("/groups", json={"participants": ["Asha"]})
    assert response.status_code == 400


@pytest.mark.parametrize(
    "changes",
    [
        {"payer": ""},
        {"payer": 5},
        {"description": 5},
        {"participants": "Dev"},
        {"participants": []},
        {"participants": [1]},
        {"participants": ["Dev", "Dev"]},
    ],
)
def test_expense_with_bad_fields_is_refused(client, changes):
    group_id = make_group(client)
    body = {"payer": "Asha", "amount": "10.00", "description": "dinner", **changes}
    assert client.post(f"/groups/{group_id}/expenses", json=body).status_code == 400


def test_expense_without_description_is_stored_blank(client):
    group_id = make_group(client)
    body = {"payer": "Asha", "amount": "10.00"}
    response = client.post(f"/groups/{group_id}/expenses", json=body)
    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_payer_not_in_group_is_refused(client):
    group_id = make_group(client)
    assert pay(client, group_id, "Mallory", "10.00").status_code == 400


def test_unknown_participant_is_refused(client):
    group_id = make_group(client)
    assert pay(client, group_id, "Asha", "10.00", ["Asha", "Mallory"]).status_code == 400


@pytest.mark.parametrize("amount", ["abc", "1.005", True, "-5.00", "0", "NaN", None])
def test_bad_amount_is_refused_not_crashed(client, amount):
    group_id = make_group(client)
    assert pay(client, group_id, "Asha", amount).status_code == 400


def test_blank_group_name_is_refused(client):
    response = client.post("/groups", json={"name": "  ", "participants": ["Asha"]})
    assert response.status_code == 400


def test_blank_participant_is_refused(client):
    response = client.post("/groups", json={"name": "Trip", "participants": ["Asha", " "]})
    assert response.status_code == 400


def test_missing_group_is_404(client):
    assert client.get("/groups/999").status_code == 404
    assert client.get("/groups/99999999999999999999999").status_code == 404
    assert client.get("/groups/999/settlement").status_code == 404
    assert client.get("/groups/999/summary").status_code == 404
    assert pay(client, 999, "Asha", "10.00").status_code == 404


def test_names_with_quotes_cannot_break_sql(client):
    evil = "Dev'); DROP TABLE groups; --"
    group_id = make_group(client, [evil, "Asha"])
    assert client.get(f"/groups/{group_id}").json()["participants"][0] == evil
