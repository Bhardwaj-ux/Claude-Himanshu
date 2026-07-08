#!/bin/bash
set -o errexit

python manage.py migrate --noinput
python manage.py seed_demo
