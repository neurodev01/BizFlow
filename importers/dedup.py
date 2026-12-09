import hashlib

def _norm_text(value) -> str:
    return " ".join(str(value).split()) if value is not None else ""


def _to_kopecks(value) -> str:
    return str(int(value * 100)) if value is not None else ""


def make_external_id(transaction) -> str:
    parts = [
        _to_kopecks(transaction.amount),
        transaction.transaction_type,
        transaction.date.strftime("%Y-%m-%d %H:%M:%S"),
        _norm_text(transaction.description),
        _norm_text(transaction.counterparty),
        _to_kopecks(transaction.balance),
    ]
    raw = "|".join(parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()    