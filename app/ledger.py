"""Post each expense into a journal and net the balances."""


class _Journal:
    def __init__(self) -> None:
        self.entries: list[tuple[str, int]] = []
        self.rupees: dict[str, int] = {}

    def burden(self, name: str) -> int:
        return self.rupees.get(name, 0)

    def note_rupee(self, name: str) -> None:
        self.rupees[name] = self.rupees.get(name, 0) + 1

    def post(self, name: str, paise: int) -> None:
        self.entries.append((name, paise))

    def balances(self) -> dict[str, int]:
        totals: dict[str, int] = {}
        for name, paise in self.entries:
            totals[name] = totals.get(name, 0) + paise
        return {name: paise for name, paise in totals.items() if paise}


def _paise(amount: object) -> int:
    whole, frac = str(amount).split(".")
    return int(whole) * 100 + int(frac[:2])


def _order(journal: _Journal, participants: list[str]) -> list[int]:
    loads = [journal.burden(name) for name in participants]
    return sorted(range(len(participants)), key=lambda index: (loads[index], index))


def _shares(journal: _Journal, total: int, participants: list[str]) -> list[int]:
    rupees, dust = divmod(total, 100)
    base, extra = divmod(rupees, len(participants))
    shares = [base * 100 for _ in participants]
    for index in _order(journal, participants)[:extra]:
        shares[index] += 100
        journal.note_rupee(participants[index])
    if dust:
        shares[0] += dust
    return shares


def net_balances(expenses: list[dict]) -> dict[str, int]:
    journal = _Journal()
    for expense in expenses:
        participants = [str(person) for person in expense["participants"]]
        total = _paise(expense["amount"])
        shares = _shares(journal, total, participants)
        payer = str(expense["payer"])
        journal.post(payer, total)
        for person, share in zip(participants, shares, strict=True):
            journal.post(person, -share)
    if sum(paise for _, paise in journal.entries) != 0:
        raise RuntimeError("ledger does not balance")
    return journal.balances()
