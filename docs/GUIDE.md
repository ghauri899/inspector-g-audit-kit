# Inspector G: beginner's guide

This guide takes you to your first audit report in about 10 minutes. You don't need audit or security experience. Copy the commands exactly as shown.

---

You already use Claude Code, in the terminal or in VS Code (or Cursor). This guide covers only the audit kit. If you don't use Claude Code yet, set it up first: https://code.claude.com/docs

## What you need

- The project you want to audit, open on your computer.
- **Python 3.9 or newer**, used to build the report page. Check with `python3 --version` (Windows: `py --version`).

---

## Step 1. Install the kit (one time)

**In the terminal (Claude Code CLI):** start `claude` and type these two lines, one after the other:
```
/plugin marketplace add ghauri899/inspector-g-audit-kit
/plugin install inspector-g@inspector-g-kit
```
Then type `/exit` and start `claude` again.

**In VS Code (Claude Code extension):**
1. In the Claude chat panel, type `/plugins` and press Enter.
2. Open the marketplaces section and add `ghauri899/inspector-g-audit-kit`.
3. Find **inspector-g** in the list, click **Install**, and choose **User** scope (so it works in every project).
4. Reload the window: `Ctrl+Shift+P` (Mac: `Cmd+Shift+P`), then **Developer: Reload Window**.

The terminal and VS Code share installed plugins, so you only need to install it once.

**Check it worked:** type `/inspector-g:` (with the colon). A list of commands such as `quick`, `audit` and `ui` should appear.

---

## Step 2. Run your first audit

Open the project first:
- **Terminal:** `cd path/to/the-project`, then `claude`.
- **VS Code:** open the project folder (**File > Open Folder**), then open the Claude chat panel.

Start with a quick scan. It takes a few minutes and shows the biggest risks first:
```
/inspector-g:quick
```

When you're ready for the complete audit:
```
/inspector-g:audit
```

**What happens next:**
1. Claude asks up to 4 short questions, such as "Do we have a staging site?" If you don't know an answer, say "I don't know". Claude will then audit the code only and say so in the report.
2. It shows a table of which areas apply to this project (frontend, backend, billing and so on). If something is wrong, tell it, for example "there is no billing in this project".
3. It works through each area. Claude asks your permission before running commands. Allow reading files and running the kit's scanners. **Do not allow** anything that deletes files, pushes code, or touches a live production site.
4. At the end it tells you how many problems it found and where the report is.

A full audit of a big project can take a while. You can audit one area at a time instead (see the cheat sheet below).

## Step 3. Open the report

The results are in a new folder called `audit-output` inside the project. Open **`audit-output/report.html`** in your browser: double-click it in your file explorer, or in VS Code right-click it and choose **Reveal in File Explorer** (Mac: **Reveal in Finder**). It works without internet.

If the report needs rebuilding (for example after editing a file), type this in Claude:
```
/inspector-g:report
```

**How to read the report:**
- **Overview** shows how many problems there are and which ones to fix first.
- **Findings** lists every problem. Click one to see what is wrong, why it matters, the proof, how to fix it, and how to check the fix worked.
- Severity tells you when to fix: **Critical** today, **High** this week, **Medium** this month, **Low** when convenient, **Info** for your information only.
- Use the **Your progress** box on each finding to mark it Fixed. This is saved in your browser only.
- **Copy as ticket** copies one finding as formatted text to paste into any ticket tool. For ClickUp there are faster ways (see Step 5).
- **Test plan** lists the tests to add so each problem stays fixed.
- **Not checked** lists what the audit could not check and what it needs to check it.

## Step 4. After the audit

1. Add `audit-output/` to the project's `.gitignore`. The report describes weaknesses, so do not commit it or share it publicly.
2. Fix the problems, starting with Critical.
3. Run the same command again to confirm the fixes.
4. Type `/inspector-g:retro` and tell Claude which findings were wrong or missing. The kit learns from this for the next audit.

## Step 5. Send findings to ClickUp (optional)

Choose one way:

**A. Pick findings in the report (easiest).** In the report, open **Send to ClickUp**. Tick the findings you want (or use **Select Critical + High**). Type a **Ticket prefix** if you want one (it goes in square brackets at the start of each task name; if you leave it empty it is `[INTERNAL]`), then click **Create tickets**. Copy the command it shows, paste it into Claude Code with the project open, and press Enter.

**Or type the command yourself:**
```
/inspector-g:clickup [INTERNAL] critical and high
```
The word in square brackets is the prefix for the task names. Leave it out and `[INTERNAL]` is used.
Either way, Claude asks which ClickUp list to use, shows the tasks it will create, and waits for your yes. Each finding becomes one task with the right priority (Critical becomes Urgent, High stays High, Medium becomes Normal, Low stays Low) and tags. Running it again updates the same tasks instead of making duplicates. The report then shows an **Open in ClickUp** button on each finding.

The first time only, connect ClickUp to Claude:
- **Terminal:** run `claude mcp add --transport http clickup https://mcp.clickup.com/mcp`, start `claude`, type `/mcp` and sign in to ClickUp.
- **VS Code:** type `/mcp` in the Claude panel, click **Add server**, choose HTTP, paste `https://mcp.clickup.com/mcp`, then sign in.

**B. Spreadsheet import (no setup).** On the **Send to ClickUp** page, tick findings and click **Download CSV of selected** (or use **Download for ClickUp** on the Findings page). In ClickUp, choose **Import**, then **Spreadsheet**, pick the downloaded file and the list, check that Task Name, Description, Priority and Tags are matched, and import.

Use a private ClickUp list for security findings. Everyone with access to the list, including guests, can read the tasks.

---

## Cheat sheet

Type these in Claude (terminal or VS Code chat panel) with the project open. You can add details after any command, for example `/inspector-g:ux the signup flow`.

| I want to... | Type |
|---|---|
| See the biggest risks fast | `/inspector-g:quick` |
| Audit everything | `/inspector-g:audit` |
| Audit only the frontend (with UX/UI) | `/inspector-g:frontend` |
| Audit only the backend | `/inspector-g:backend` |
| Review how the app looks | `/inspector-g:ui` |
| Review how easy the app is to use | `/inspector-g:ux` |
| Check accessibility | `/inspector-g:a11y` |
| Check page speed | `/inspector-g:perf` |
| Check security | `/inspector-g:security` |
| Check that users and customers can't see each other's data | `/inspector-g:rbac` |
| Check billing, payments and invoices | `/inspector-g:billing` |
| Check servers, cloud and deployment | `/inspector-g:infra` |
| Check webhooks, queues and integrations | `/inspector-g:integrations` |
| Check personal data and GDPR | `/inspector-g:privacy` |
| Check if it is ready for production traffic | `/inspector-g:reliability` |
| Check code quality and tests | `/inspector-g:quality` |
| Check AI or chatbot features | `/inspector-g:ai` |
| Rails or NestJS specific checks | `/inspector-g:rails` or `/inspector-g:nest` |
| Rebuild the report page | `/inspector-g:report` |
| Send findings to ClickUp | `/inspector-g:clickup` |
| Tell the kit what it got right or wrong | `/inspector-g:retro` |

Plain words also work: "check the billing logic", "is the onboarding easy?".

**For screenshots in UI and UX reviews:** start the app locally (for example `npm run dev`) and give Claude the address, such as `http://localhost:3000`, and a **test** login. Never give a real customer's login.

---

## Safety rules

- Audit on your own computer or on a staging site. **Never point it at a live production site, and never give it production passwords.**
- If a project contains real customer data, ask your lead before running the audit.
- Read every permission request before you allow it. When in doubt, say no and ask.
- Do not paste report contents into public places (GitHub issues, public chats).

---

## Updating and removing

- **Update the kit:** type `/plugins` in Claude (terminal or VS Code), select **inspector-g** and update it. From a shell you can also run `claude plugin update inspector-g`. Then restart Claude.
- **Remove the kit:** uninstall it from the same `/plugins` screen, or run `claude plugin uninstall inspector-g`.

## Problems and fixes

| Problem | Fix |
|---|---|
| `/inspector-g:` shows nothing | Restart Claude (terminal: `/exit`, then `claude`; VS Code: **Developer: Reload Window**). Then type `/plugins` and check that `inspector-g` is installed and enabled. |
| `python3: command not found` (Windows) | Use `py` instead of `python3`, or install Python from python.org and tick "Add to PATH". |
| The report shows 0 findings | Run `/inspector-g:report` again. If it still shows 0, open `audit-output/02-findings.md`; if that has findings, report a problem (see below). |
| `/inspector-g:clickup` says ClickUp is not connected | Connect it once (see Step 5), then run the command again. Or use **Download for ClickUp** in the report. |
| The audit stops or runs out of space on a big project | Run one area at a time (`/inspector-g:security`, then `/inspector-g:billing` ...). Each adds to the same report. |
| Claude asks to install a tool (for example Playwright or Brakeman) | It is optional. Say yes only if your team allows installing tools in this project. Otherwise say no; the audit continues without it. |
| Each skill appears twice | The kit was installed twice (plugin and script). Remove one: `claude plugin uninstall inspector-g`, or run `./install.sh --uninstall` from the kit folder. |

## Words you will see

| Word | Meaning |
|---|---|
| Finding | One problem the audit found |
| Severity | How urgent the problem is |
| Confirmed / Possible | Proven with evidence / likely but needs a human to check |
| Coverage | The list of every check and its result |
| Tenant | One customer company in a SaaS product |
| RBAC | Who is allowed to do what (roles and permissions) |
| Staging | A copy of the app for testing, not used by real customers |

## Getting help

- Something wrong in the kit, a missed problem or a false alarm: open an issue at https://github.com/ghauri899/inspector-g-audit-kit/issues. **Never include client code, names or data.**
- Claude Code itself: https://code.claude.com/docs
