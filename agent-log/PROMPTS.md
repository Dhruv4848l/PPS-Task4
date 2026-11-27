# Prompt log

## Prompt 1 (2026-11-27 17:13:18 +05:30; logged when starting Task 4)

`	ext
anyway, next is task 4 to complete
`

Read the supplied handout, strategy, and setup instructions. Created the repository and wrote the plan in NOTES.md before implementing the backtest.
## Prompt 2 (2026-11-27 17:16:10 +05:30)

```text
This is the dedicated session for Task 4. Keep the existing Git history. Read `AGENT-SETUP-PROMPT.md` and append this message to `agent-log/PROMPTS.md`. Read `HANDOUT.md`, `data/batch-afternoon/STRATEGY.md`, `NOTES.md`, and Part C of `../TEST-CHECKLIST.md`.

Review the draft plan in `NOTES.md`. Explain when EMA orders fill, what happens when the price gaps through the stop, how STOP takes priority over an EMA-cross exit, whether an exit bar can generate a fresh entry signal, and how you’ll calculate drawdown. If the organisers haven’t confirmed fill timing, document next-bar open as an assumption for both EMA orders. Show me the plan and wait for approval before coding.
```

Reviewed the setup, handout, afternoon strategy, draft notes, Part C of the checklist, and the organiser-answer tracker. Updated NOTES.md with the proposed plan for approval.
Commands run: Get-Date, Get-Content, Select-String, and read-only Git checks.

## Prompt 3 (2026-11-27 17:16:34 +05:30)

```text
Stop after Step 3 of the Task 4 tracker. Show me the plan in `NOTES.md`, including fill timing, stop priority, same-bar re-entry, and drawdown. Keep any unanswered organiser questions labelled as assumptions. Wait for my approval before starting Step 4.
```

Limited work to Step 3 and recorded the proposed assumptions and approval gate in NOTES.md.
Commands run: Get-Date and git diff --check.


## Prompt 4 (2026-11-27 17:18:05 +05:30)

```text
go on step 4
```

Implemented and tested the handout indicators in indicators.py and tests/test_indicators.py. Recorded verification in NOTES.md.
Commands run: Get-Date, python -m pytest -v, and Git checks.

## Prompt 5 (2026-11-27 17:28:10 +05:30)

```text
Complete **Step 5 only** from the Task 4 tracker. Log this prompt and reuse the verified indicators. Follow the fill-timing assumptions in `NOTES.md`.

Implement the long-only trade loop. Queue an entry only when flat at the signal bar’s close, EMA10 crosses above EMA30, and RSI is strictly above 55. Fill entries and EMA-cross exits at the next bar’s open. Set the fixed stop from the raw entry price and the signal bar’s ATR. Check it from the entry-fill bar onward and apply the documented gap and stop-priority rules. Close any remaining position at the final close with `END`. An order that needs a bar beyond the file expires.

Add focused tests for next-open fills, RSI exactly 55, gap and intrabar stops, stop priority, a fresh entry signal on an exit bar, and end-of-data behavior. Run the full test suite and show me the results and changed files. If Git is still read-only, report the pending commit. **Stop before Step 6**, where we add slippage and brokerage.
```

Implemented the raw-price trade loop in backtest.py and verified it with the full suite and the afternoon CSV.

## Prompt 6 (2026-11-27 17:28:59 +05:30)

```text
after each step update the notes.md file with the work it covered, as it did after task 3
```

Updated NOTES.md with Step 5 coverage and results. Commands run: Get-Date, python -m pytest -v -p no:anyio, a Python CSV smoke run, git diff --check, and git add (blocked by read-only .git).

## Prompt 7 (2026-11-27 17:33:38 +05:30)

```text
Complete **Step 6 only** from the Task 4 tracker. Log this prompt. For each trade, add ₹0.40 per share to the raw buy fill and subtract ₹0.40 per share from the raw sell fill, including `STOP`, `EMA_CROSS`, and `END` exits. Use 400 shares and charge ₹20 brokerage per order, for ₹40 total. Calculate net P&L as `(adjusted exit − adjusted entry) × 400 − 40`. Keep full precision and leave the stop calculation based on the raw entry price.

Add hand-calculated tests for each exit type and run the full suite. Show one worked trade with raw fills, adjusted fills, brokerage, and net P&L. Append a **Step 6 verification** section to `NOTES.md` with the changes, test results, and commit status. Stop before Step 7, which generates `trades.csv` and `summary.json`.
```

Added per-trade slippage, brokerage, quantity, and net P&L in backtest.py. Added three hand-calculated tests in tests/test_backtest.py and recorded the results and pending commit in NOTES.md.
Commands run: Get-Date, python -m pytest -v -p no:anyio, git add (blocked by read-only .git), and git diff --check.

## Prompt 8 (2026-11-27 17:36:22 +05:30)

```text
> Complete **Step 7 only** from the Task 4 tracker and log this prompt. Add a command-line entry point that reads the supplied afternoon OHLCV CSV, runs the backtest, and writes `trades.csv` and `summary.json`.
>
> Use this exact CSV header: `n,entry_time,entry_price,exit_time,exit_price,exit_reason,qty,costs,pnl`. Number trades from 1 in fill order. Use the IST labels of the bars where fills occurred, adjusted fill prices, and brokerage only in `costs`. Format prices and rupee amounts to two decimals.
>
> In `summary.json`, include trade count, wins, win rate, net P&L, max drawdown in rupees and percent, and profit factor. Calculate metrics from unrounded net P&L. A win requires P&L strictly above zero. Follow the drawdown method in `NOTES.md`. Format rupees and percentages to two decimals and profit factor to three, with `n/a` when there are no losing trades.
>
> Run the full test suite and generate both files from the supplied dataset. Show the command, CSV header, trade count, and summary. Append **Step 7 verification** to `NOTES.md` with the results and Git status. **Stop before Step 8**, where we independently trace trades and check the totals.
```

Added run_backtest.py and report tests, generated trades.csv and summary.json, and recorded Step 7 verification in NOTES.md.
Commands run: Get-Date, python -m pytest -v -p no:anyio, python run_backtest.py with the afternoon CSV, git add (blocked by read-only .git), and git diff --check.

## Prompt 9 (2026-11-27 17:40:01 +05:30)

```text
Complete **Step 8 only** from the Task 4 tracker and log this prompt. Independently trace the first three trades from the original OHLCV CSV and the handout formulas. For each trade, show the entry signal bar, EMA10 and EMA30 on that bar and the preceding bar, signal RSI and ATR, next-open entry, fixed stop, exit trigger and fill, slippage, brokerage, and net P&L. Compare each result with `trades.csv`.

Recalculate the summary from all 43 trades. Use full-precision fills when checking net P&L, profit factor, and drawdown. Identify the peak and trough behind the maximum drawdown. Also check one actual gap-stop trade if present, and say if the dataset has none.

Append **Step 8 verification** to `NOTES.md` with the three trade traces, summary cross-check, any discrepancies, and Git status. If you find a discrepancy, show the evidence before changing the implementation. **Stop before Step 9**, which covers byte-for-byte rerun verification.
```

Independently reconstructed all trades and summary metrics from the original OHLCV CSV with Decimal arithmetic. Recorded the first three traces, a gap stop, and the drawdown peak and trough in NOTES.md. Reports matched.
Commands run: Get-Date, standalone Python audit from PowerShell, git add (blocked by read-only .git), and git diff --check.

## Prompt 10 (2026-11-27 17:42:55 +05:30)

```text
Complete **Step 9 only** from the Task 4 tracker and log this prompt. Run the CLI twice on the original afternoon CSV, using the same temporary output directory. After the first run, snapshot both output files. After the second run, compare `trades.csv` and `summary.json` byte for byte against both the snapshots and the saved workspace reports. Show each file’s SHA-256 hash and report any differences.

Run the full pytest suite. Append **Step 9 verification** to `NOTES.md` with the commands, byte-comparison results, test count, and Git status. Stop before Step 10, which finalizes the README and notes.
```

Ran the CLI twice in one temporary output directory, copied first-run snapshots, and verified all four byte comparisons and SHA-256 hashes. All 30 tests passed. Recorded Step 9 verification in NOTES.md.
Commands run: Get-Date, python run_backtest.py twice, Copy-Item, Python byte comparison and SHA-256, python -m pytest -v -p no:anyio, git add (blocked by read-only .git), and git diff --check.

## Prompt 11 (2026-11-27 17:45:10 +05:30)

```text
Complete **Step 10 only** and log this prompt. First, reproduce the break-even bug using a raw buy of ₹100.00 and sell of ₹100.90. Fix the monetary calculation so this trade has exactly zero net P&L without rounding genuine gains or losses to cents before computing metrics. Add a regression test that checks zero P&L, zero wins, and profit factor `n/a`. Rerun the suite and compare both regenerated afternoon reports byte for byte with the Step 9 snapshots or hashes.

Finalize `README.md` with the exact run and test commands, input path, output files, and summary field formats. Update `NOTES.md` with the break-even correction, how it was verified, the documented strategy assumptions, and the Git status. Keep the existing step-by-step verification notes. **Stop before Step 11**, which covers export, final commit, and hand-in.
```

Reproduced the floating-point break-even loss, added a failing regression, fixed monetary arithmetic with Decimal, verified all 31 tests and both Step 9 report hashes, and finalized README.md and the Step 10 notes.
Commands run: Get-Date, Python break-even reproduction, targeted pytest, full pytest, python run_backtest.py with a temporary output directory, byte and SHA-256 checks, and Git status and diff checks.

## Prompt 12 (2026-11-27 17:49:40 +05:30)

```text
Complete **Step 11 only** and log this prompt. Export the dedicated Task 4 chat into `agent-log/`. Review the export and staged files for credentials and unrelated content. Include the README, notes, source, tests, reports, and chat export in the final commit. If Git still can’t write to `.git`, give me the exact commands to run from PowerShell.

Push to the private **Task 4** repository after I provide its URL. Add the organiser as a collaborator once I provide their GitHub username. Report the final commit hash, working-tree status, and whether the push and collaborator invite succeeded.

I will add the repo once all the tasked gets verified, then you push it
```

Saved a manual copy of the visible Task 4 chat in agent-log/chat.md. Reviewed the export and hand-in file list, scanned for credential patterns, and reran all 31 tests. Git staging was blocked, and remote hand-in awaits the private repository URL and organiser username.
Commands run: Get-Date, git status, git add (blocked by read-only .git), file and credential scan, python -m pytest -q -p no:anyio, and git diff --check.

## Prompt 13 (2026-11-27 17:55:33 +05:30)

```text
Finish the local part of **Step 11**. Add `.gitattributes` entries to pin `trades.csv` and `summary.json` to LF so Windows checkouts preserve the verified report bytes. Stage the reviewed Task 4 files, including the README, notes, tests, reports, and `agent-log/chat.md`. Create the final commit and report its hash, working-tree status, and whether both reports still match their Step 9 hashes.

If Git still cannot create `.git/index.lock`, give me the exact PowerShell commands to stage and commit the reviewed files. **Wait for my approval and the private Task 4 repository URL before pushing.**
```

Added .gitattributes to pin both reports to LF, confirmed the Step 9 SHA-256 hashes, and retried staging. Git could not create .git/index.lock.
Commands run: Get-Date, Get-FileHash, git check-attr, git hash-object, git diff --check, git add, and git status.

## Prompt 14 (2026-11-27 18:00:21 +05:30)

```text
[https://github.com/Dhruv4848l/PPS-Task4](https://github.com/Dhruv4848l/PPS-Task4)
```

Recorded the Task 4 repository URL and verified the local hand-in commit and report hashes. Push approval is pending.
Commands run: Get-Date, git status, git rev-parse, GitHub visibility lookup, and Get-FileHash.

## Prompt 15 (2026-11-27 18:05:58 +05:30, logged retrospectively)

```text
approve it
```

The user approved pushing to the Task 4 repository. The browser could not verify the repository visibility and no push occurred.

## Prompt 16 (2026-11-27 18:05:58 +05:30)

```text
connect github
```

Found the GitHub integration available for setup. The Windows credential helper and Git config are inaccessible from this session. No remote was added.
Commands run: Get-Date, git remote, git log, git credential-manager github list, git remote add, and git status.
