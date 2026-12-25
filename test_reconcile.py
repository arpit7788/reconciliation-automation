from reconcile import DEMO_A, DEMO_B, DEMO_TRACKER, reconcile

def test_demo():
    distribution, exceptions, summary = reconcile(DEMO_A, DEMO_B, DEMO_TRACKER)
    assert summary == {"items": 6, "reconciled": 2, "exceptions": 4, "recipients": 1}
    assert distribution == [{"owner": "Alex Example", "email": "alex@example.com"}]
    assert {e["issue"] for e in exceptions} == {
        "amount_mismatch", "inactive_owner", "only_in_a", "only_in_b"}

def test_missing_owner():
    _, exceptions, _ = reconcile({"I1": "1"}, {"I1": "1"}, {})
    assert exceptions == [{"item_id": "I1", "issue": "missing_owner"}]

def test_amount_format_insensitive():
    tracker = {"I1": {"owner": "A", "email": "a@example.com", "active": "yes"}}
    distribution, exceptions, _ = reconcile({"I1": "10.00"}, {"I1": "10"}, tracker)
    assert len(distribution) == 1 and not exceptions
