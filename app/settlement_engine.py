from app.currency_utils import format_paise, parse_paise


def shares_paise(total, count):
    """Split whole rupees first; leftover ₹1s go to the earliest names. Paise split the same way."""
    rupees, cents = divmod(total, 100)
    shares = []
    for index in range(count):
        rupee_share = rupees // count + (1 if index < rupees % count else 0)
        cent_share = cents // count + (1 if index < cents % count else 0)
        shares.append(rupee_share * 100 + cent_share)
    return shares


def balances_for(expenses, members):
    """Net paise per member. Positive = owed money, negative = owes money."""
    balances = {member: 0 for member in members}
    for expense in expenses:
        total = parse_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] += total
        shares = shares_paise(total, len(participants))
        for person, share in zip(participants, shares, strict=True):
            balances[person] -= share
    return balances


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors = [[-amount, name] for name, amount in balances.items() if amount < 0]
    creditors = [[amount, name] for name, amount in balances.items() if amount > 0]
    transfers = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        paid = min(debtors[i][0], creditors[j][0])
        transfers.append(
            {"from": debtors[i][1], "to": creditors[j][1], "amount": format_paise(paid)}
        )
        debtors[i][0] -= paid
        creditors[j][0] -= paid
        if debtors[i][0] == 0:
            i += 1
        if creditors[j][0] == 0:
            j += 1
    return transfers
