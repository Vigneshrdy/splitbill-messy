def group_payload(group_id, name, participants):
    return {"id": group_id, "name": name, "participants": list(participants)}


def expense_payload(expense_id, payer, amount, description, participants):
    return {
        "id": expense_id,
        "payer": payer,
        "amount": amount,
        "description": description,
        "participants": list(participants),
    }
