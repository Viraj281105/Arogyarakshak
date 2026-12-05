# End-to-end tests

Playwright against the **running** local stack, in the installed Google Chrome. Synthetic data only.

```powershell
.\scripts\stack.ps1 up
```

```powershell
.\.venv\Scripts\python.exe scripts\synthetic_docs.py
```

```powershell
npm --prefix tests/e2e ci
```

```powershell
npm --prefix tests/e2e test
```

- A test marked `test.fail` records a known defect; it turns red when the defect is fixed.
- The `phone` project is the web app at phone size, not the native app.
- Extraction accuracy by document variant: `scripts/evaluate_synthetic_docs.py`.
