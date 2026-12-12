# SplitBill

A group records who paid. The settlement says who pays whom, in rupees.

Amounts are rupee strings with two decimal places, such as `"100.00"`.

An expense is split equally across its participants, in the order they are listed. Divide the bill into whole rupees. The payer is owed the full amount, then owes their own share like everyone else.

Keep a count of how many leftover rupees each person has received on earlier expenses in the group. The leftover rupees on this expense go, one each, to the participants with the smallest count. Ties go to the earlier name in this expense's list. Anyone not on this expense is skipped for this bill.

Anything under ₹1 is not a leftover rupee. It stays with the earliest name on this expense and does not change their count.

The settlement is the net of every expense, in the order the expenses were recorded. Walk the people who owe money in group order, and pay the people who are owed money in group order. Each transfer is the smaller of the two remaining amounts. Move on when that person's balance is cleared. No one both pays and receives.

Example. One dinner. Asha pays `"100.00"` for Dev, Rhea, and Asha, in that order. Nobody has a leftover yet, so the earlier name takes the ₹1. Dev pays Asha `34.00`. Rhea pays Asha `33.00`.

Example. A second dinner on that group. Asha pays `"100.00"` for Dev, Rhea, and Asha again. Dev already received a leftover rupee, so Rhea takes this one. Dev pays Asha `67.00` in total. Rhea pays Asha `67.00` in total.

Example. After that first dinner, Rhea pays `"10.50"` for Rhea and Dev, in that order. The `0.50` stays with Rhea and does not add to Rhea's count. Asha then pays another `"100.00"` for Dev, Rhea, and Asha. Rhea is still tied with Asha for the smallest count, and Rhea is listed earlier, so Rhea takes the ₹1. Dev pays Asha `72.00` in total. Rhea pays Asha `62.00` in total.

Example. The group is Dev, Rhea, Asha, Kabir, in that order. Kabir pays `"200.00"` for Dev and Rhea. Asha pays `"100.00"` for Dev and Rhea. Dev pays Asha `100.00`, then Dev pays Kabir `50.00`, then Rhea pays Kabir `150.00`.

`POST /groups` with `name` and `participants` returns `201` and `{id, name, participants}`.

`POST /groups/{id}/expenses` with `payer`, `amount`, `description`, and optional `participants` returns `201`. Omitted participants means the whole group, in the group's order.

`GET /groups/{id}/settlement` returns `{transfers: [{from, to, amount}]}`.

A missing group is `404`. A bad amount, an unknown person, or an empty name is `400` or `422`, never `500`.

Names are stored as given, including apostrophes. `O'Brien` is a valid participant.

Paying only for yourself creates no transfer.

Example. An expense that leaves out `participants` is split across every person in the group, in that order.

Example. A payer who is not in the group is rejected with `400` or `422`.

Example. A blank group name, or a blank participant, is rejected with `400` or `422`.
