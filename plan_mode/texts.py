"""User-facing approval-card labels, English and Polish."""
from __future__ import annotations

TEXTS = {
    "en": {
        "approve_rev": "Approve plan rev {revision}",
        "approve_auto": "Approve, auto-accept edits",
        "approve_review": "Approve, review each file edit",
        "keep": "Keep planning",
        "question_full": "Approve plan rev {revision} ({name}) and start implementing it? [plan-mode {nonce}]",
        "question_card": "Approve plan rev {revision} ({name})? {summary}Full plan: /planmode show [plan-mode {nonce}]",
    },
    "pl": {
        "approve_rev": "Zatwierdź plan, wersja {revision}",
        "approve_auto": "Zatwierdź, auto-akceptuj edycje",
        "approve_review": "Zatwierdź, przeglądaj każdą edycję",
        "keep": "Planuj dalej",
        "question_full": "Zatwierdzić plan w wersji {revision} ({name}) i zacząć wykonanie? [plan-mode {nonce}]",
        "question_card": "Zatwierdzić plan w wersji {revision} ({name})? {summary}Cały plan: /planmode show [plan-mode {nonce}]",
    },
}


def ui_lang() -> str:
    try:
        from agent.i18n import get_language
        return "pl" if str(get_language()).lower().startswith("pl") else "en"
    except Exception:
        return "en"


def text(key: str, **kw) -> str:
    return TEXTS[ui_lang()][key].format(**kw)
