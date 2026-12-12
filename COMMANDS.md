# Session commands

The lines below are the ones you type. Install steps are in [STARTER.md](STARTER.md).

On Windows, use Git Bash. If `python` is not found, use `python3` for the virtualenv line only. After the toolbox is on, `python` and `pytest` work.

Run every block from the `splitbill-messy` folder, except the first one.

## 1. Your copy

```bash
gh repo fork akhilmadhumenon/splitbill-messy --clone
cd splitbill-messy
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

This worked when the start of the line shows `(.venv)` and the install finishes without an error.

Your fork address is `https://github.com/` plus your username plus `/splitbill-messy`. Keep it. You paste it later.

## 2. The dinner

```bash
source .venv/bin/activate
python -m app.demo
pytest
```

This worked when the demo prints a settlement, and the last line of `pytest` includes `2 passed`. The amounts will not be Dev ₹34.00 and Rhea ₹33.00. That is the bug.

## 3. A new terminal

Each new Terminal or Git Bash window starts with the toolbox off. Before `python` or `pytest` again:

```bash
cd splitbill-messy
source .venv/bin/activate
```

## 4. Map the code

Paste this into the agent chat. Do not send it until you have read it.

In VS Code, start the line with `#codebase`. In Cursor and Claude Code, paste it as written.

```text
Read the spec and the source folder. List the modules, what each one does, and which parts of the code disagree with the spec. Do not change anything yet.
```

This worked when the answer names the modules and does not edit any file. If it misses a file you know about, attach that file and ask again.

## 5. Refactor

Paste this into the same chat.

```text
Read the spec. Make the behavior match it. Fix the logic, the storage, and the error handling if they disagree. Only change the source folder. Do not change URLs, public names, or existing tests. Then run the tests and show me the diff.
```

This worked when you can read a diff. Reject a change outside the source folder, a renamed public name, or a deleted test.

## 6. Let it run the check

Paste this when you want the agent to run the commands.

```text
Run the tests and the demo. If anything disagrees with the spec, fix it, run again, and stop when both match. Show me the diff.
```

Approve the test commands. Refuse anything else.

## 7. The rules file

Open the file for the editor you are using. Create it if it is not there yet.

- VS Code: `.github/copilot-instructions.md`
- Cursor: `.cursorrules`, or the first file in `.cursor/rules/`, or `.cursor/rules/workshop.mdc`
- Claude Code: `CLAUDE.md` (`/init` drafts one; then edit the draft)

Write one line for each rule in the spec that has a number, a unit, or a status code. Then start a new chat and paste:

```text
What rules must every change in this repo follow?
```

This worked when the new chat repeats those rules. If it cannot, the file is in the wrong place.

## 8. Claude Code

Skip this module if you are in VS Code or Cursor.

From `splitbill-messy`:

```bash
claude
```

Inside that session:

```text
/permissions
/clear
/compact
```

To see what changed:

```bash
git diff
```

## 9. Submit

The fork has to be public. The checker scores the default branch.

```bash
git add -A
git commit -m "Repair the settlement"
git push
```

This worked when the push finishes without an error.

Open https://baseline-production-3bfd36c9.up.railway.app and paste your fork link and the city `blr`. A new check replaces your previous score.

If that page is down, open an issue on `akhilmadhumenon/splitbill-messy` and choose **Score my fork**. Paste the same link and city.

## 10. Pull

Run this only when the screen says pull.

```bash
git fetch upstream
git merge upstream/main
```

This worked when your folder has the new change and your own edits are still there.
