"""Polish approval-card labels and typed-word approval."""
import pytest

from plan_mode import plugin as pm
from plan_mode import texts
from plan_mode.approval import is_typed_approval
from test_approval_card import answer_card, state, submit, no_review_offer  # noqa: F401
from test_levers import make_plugin, write_plan  # noqa: F401
from test_plan_mode import (  # noqa: F401
    _submit, _submit_result, clarify_plan, plan_profile, plugin, session_env, submitted_plan,
)


@pytest.mark.parametrize("word", ["Zatwierdzam", "zatwierdzam.", "AKCEPTUJĘ", "akceptuje", "działaj!",
                                  "dzialaj", "robimy", "Zatwierdź", "  zatwierdzam  "])
def test_typed_approval_true(word):
    assert is_typed_approval(word)


@pytest.mark.parametrize("word", ["tak", "ok", "zatwierdzam, ale zmień krok 2", "nie zatwierdzam", "", None])
def test_typed_approval_false(word):
    assert not is_typed_approval(word)


@pytest.fixture
def polish(monkeypatch):
    monkeypatch.setattr(texts, "ui_lang", lambda: "pl")


@pytest.fixture
def card(make_plugin, session_env):
    session_env["HERMES_SESSION_PLATFORM"] = "cli"
    p = make_plugin("approval_card")
    path = write_plan(p)
    return p, path


def test_polish_card_choices(polish, card):
    p, path = card
    result = submit(p, path)
    nonce = state(p)["submission"]["clarify"]["nonce"]
    assert result["clarify"]["choices"] == ["Zatwierdź, auto-akceptuj edycje", "Planuj dalej"]
    q = result["clarify"]["question"]
    assert q.startswith("Zatwierdzić plan w wersji 1 (") and "Cały plan: /planmode show" in q
    assert f"[plan-mode {nonce}]" in q


def test_polish_card_review_choice(polish, card, monkeypatch):
    monkeypatch.setattr(pm, "_edit_review_available", lambda: True)
    p, path = card
    result = submit(p, path)
    assert result["clarify"]["choices"][0] == "Zatwierdź, auto-akceptuj edycje"
    assert result["clarify"]["choices"][-1] == "Planuj dalej"


@pytest.mark.parametrize("plan_profile", ["classic"])
def test_polish_gate_bypassed_choices(polish, clarify_plan):
    block = clarify_plan
    assert block["choices"] == ["Zatwierdź plan, wersja 1", "Planuj dalej"]
    assert block["question"] == (f"Zatwierdzić plan w wersji 1 (plan.md) i zacząć wykonanie? "
                                 f"[plan-mode {block['nonce']}]")


def test_english_default(card):
    p, path = card
    assert submit(p, path)["clarify"]["choices"] == ["Approve, auto-accept edits", "Keep planning"]


@pytest.mark.parametrize("lang", ["en", "pl"])
def test_typed_word_approves(monkeypatch, card, lang):
    monkeypatch.setattr(texts, "ui_lang", lambda: lang)
    p, path = card
    result = submit(p, path)
    answer_card(p, result, "zatwierdzam")
    s = state(p)
    assert s["submission"]["status"] == "approved" and not s["active"]
    assert "edit_review" not in s


def test_typed_word_with_remark_rejects(polish, card):
    p, path = card
    result = submit(p, path)
    answer_card(p, result, "zatwierdzam, ale zmień krok 2")
    s = state(p)
    assert s["active"] and s["submission"]["status"] == "rejected"
    assert "zmień krok 2" in s["pending_note"]


def test_typed_word_stale(polish, card):
    p, path = card
    result = submit(p, path)
    path.write_text("# Changed\n")
    answer_card(p, result, "zatwierdzam")
    assert state(p)["active"] and state(p)["submission"]["status"] == "stale"
