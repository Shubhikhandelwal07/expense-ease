# Publishing from Windows

Use an empty GitHub repository you own. Suggested name **expense-ease**. Leave the README, licence and gitignore options off when creating it. The project includes its own README and ignore rules. If the name is already taken, use your new URL in the remote command.

**Description**

A Streamlit virtual CA prototype for Indian households with guided tax estimates, explainable expense categorisation, weekly forecasting and unusual payment review.

**Topics**

`python` `streamlit` `scikit-learn` `personal-finance` `expense-tracker` `time-series` `anomaly-detection` `data-visualization`

## Upload the extracted project

Open a new terminal in the folder containing app.py. Use a clean extraction. Keep actual statements, screenshots containing financial data, secrets, reports and local environments outside the project. Run each command separately.

```powershell
git init -b main
git add .
git status --short
```

Check the staged list before continuing. The two fictional CSV files, sample PDF, docs, tests and .github workflow should be present. No .venv or private files should be staged.

```powershell
git commit -m "Build Expense Ease financial planning demo"
git remote add origin https://github.com/Shubhikhandelwal07/expense-ease.git
git push -u origin main
```

If GitHub asks, sign in through the browser. If the remote already has commits, stop and compare the histories before pushing. Avoid force pushing. After upload, check the README, open the sample PDF, and review the Actions tab for the test run.

## Optional profile README entry

Use this after confirming the URL.

```markdown
### [Expense Ease](https://github.com/Shubhikhandelwal07/expense-ease)

I designed Expense Ease to help first-time users understand the difference between annual tax and the amount left to pay. The app also compares weekly spending estimates and shows when a transaction needs human review.

I tested the models on fictional transactions and documented the cases they missed.

`Python` `Streamlit` `scikit-learn` `Plotly`
```
