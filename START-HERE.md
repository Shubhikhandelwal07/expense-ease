# Expense Ease | Run and present

## First launch on Windows

1. Extract the ZIP into a new folder. In VS Code, open the folder containing app.py and requirements.txt.
2. Use Python 3.13. Open Terminal → New Terminal and run the command below. First launch needs internet for Python packages. The virtual environment is created in this folder.

```powershell
.\Start-ExpenseEase.cmd
```

3. Open [localhost:8517](http://localhost:8517) if your browser does not open. Keep the terminal running. Stop the app with Ctrl+C.
4. For VS Code debugging, select the interpreter in .venv using **Python → Select Interpreter**. The included launch configuration starts the dashboard with F5.

## Two-minute classroom demo

| Time | Click | What to show |
|---|---|---|
| 0–20s | Home → Load sample data | Compare money left this period with closing balance. Select Download PDF. |
| 20–40s | My money → Unclear transfer | Compare the pizza example with a description that needs human review. |
| 40–60s | Ask Expense Ease | Ask “Dining this month” followed by “And last month?” Show the date ranges. |
| 60–90s | Calculate my tax → Try a worked example → Explain my tax | Show why a fictional annual estimate of INR 26,000 leaves INR 6,000 after INR 20,000 in payments. |
| 90–120s | Advanced → Forecast & Alerts → Payment review | Toggle the three fictional cafe payments. Compare the repeat and the unusually large debit. Turn the preview off. |

The worked example is isolated. To include tax in a PDF, start a new scenario with fictional answers, complete the comparison, return Home and select Include annual tax. Use Privacy → Clear session data to reset the demo. The session is temporary.

## Files for your review

- [Design case study](DESIGN.md) covers the user problem, design iterations and proposed usability tasks.
- [Model details](docs/METHODS.md) covers data, evaluation and limits.
- [Sample PDF](ExpenseEase-Sample.pdf) includes both a synthetic ledger and a separate example tax calculation.
- [GitHub publishing guide](docs/GITHUB.md) includes the repository details and push commands.
