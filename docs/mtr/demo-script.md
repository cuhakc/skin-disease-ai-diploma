# MTR — Demo script (about 7 minutes)

> Say at the start: the system supports a decision, it does not give a diagnosis.

## One day before

1. On the demo laptop run `scripts/run_demo_mac.command` (macOS) or `run_demo.bat` (Windows). The first run downloads packages; do not leave it for the demo day.
2. Check that the terminal shows `RESULT: all steps passed`.
3. Put 3 test images from the HAM10000 **test split** on the desktop (Arman has the dataset): one low-risk, one high-risk, one with low confidence. Do not commit them and do not use photos of real people.
4. Go through the whole script twice with a timer. Every member says own part aloud.

## Demo

| Min | Speaker | Shown | Said |
|---|---|---|---|
| 0–1 | Almukhammed | Sign-in screen, switch RU → KK → EN | Problem, user, "not a diagnosis" |
| 1–2 | Almukhammed | Register: button disabled without consent, then account created | FR-01; consent is stored with version and time |
| 2–4 | Almukhammed | Choose photo → preview → analyse → result | Disclaimer first, then class, advice, probabilities; why the quality check only warns |
| 4–5 | Arman | The same result, `ml/reports/REPORT.md` | Rule 0.35 and its price; what is not known about phone photos |
| 5–6 | Sultan | History → delete; `http://localhost:8000/docs` or `demo_check.py` output | Another user gets 404; photo removed from disk; model runs inside the API |
| 6–7 | Sultan | CI run in GitHub, YouTrack board, burndown | Tests, progress, next sprint |

## If something fails

| Problem | Action |
|---|---|
| The app does not start | `bash scripts/run_demo_mac.command --backend-only`: the check runs the whole scenario; continue in Swagger UI |
| Port 8000 is in use | Close the old terminal window, start again |
| No internet | Works offline after the first run |
| Nothing works | Screenshots in `docs/screenshots`, in the order of the scenario; say openly that this is a fallback |
