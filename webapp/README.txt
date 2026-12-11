FishCare web app (Flask)  -  how to run
=======================================
1. This folder must sit INSIDE your PyCharm project:  FishCare/webapp/
   (next to the existing src, models and data folders)
2. In the PyCharm Terminal (it shows "(venv)"), install Flask once:
       python -m pip install flask
3. Start the app:   python webapp/app.py
   (or right-click webapp/app.py > Run)
4. Open  http://127.0.0.1:5000  in your browser.  Stop the app with Ctrl+C.

Needs the files made by Stage 6a/6b: models/fishcare_final.joblib, models/fishcare_final_info.json,
models/fishcare_ood.joblib. Without them the pages open but the scanner shows a warning.
Scans and their small pictures are saved in webapp/instance (created automatically).
