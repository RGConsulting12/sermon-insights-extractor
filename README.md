# Sermon Insight Extractor

A modular pipeline to extract critical business insights...

From the project root of sermon-insight-extractor you can still start
   the app the same way:

  python3 src/web/run_server.py

  (Use python3 if your system doesn’t have a python command.)

  Alternatives (same app, same default port 5020):

  python3 -m src.web.app

  or:

  export FLASK_APP=src/web/app.py
  flask run --port 5020

  run_server.py is the simplest: it sets the path, prints the URL, and runs
  on http://0.0.0.0:5020 (so http://localhost:5020 on your machine).

Don't forget to make the handshake: 
ssh -L 5020:127.0.0.1:5020 -L 8005:127.0.0.1:8005 rgconsulting@spark-830f
