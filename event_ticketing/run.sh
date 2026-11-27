#!/bin/bash
# One-command start (needs Docker + Python 3)
docker compose up -d
pip install -r requirements.txt
echo "Waiting for MySQL to initialise..."; sleep 25
python app.py
