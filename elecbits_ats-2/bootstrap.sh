#!/usr/bin/env bash
set -e
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp -n .env.example .env.local || true
python manage.py migrate
python manage.py seed_demo
echo ""
echo "Bootstrap complete."
echo "Run: source .venv/bin/activate && python manage.py runserver"
echo "Login with: admin@xyz.com / 12345"
