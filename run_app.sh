#!/usr/bin/env bash

set -e

echo "Starting setup..."

# ---- move to script directory ----
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BASE_DIR"

# ---- virtual env (one level up) ----
VENV_PATH="$BASE_DIR/../venv"

if [ ! -d "$VENV_PATH" ]; then
  echo "❌ Virtual environment not found at ../venv"
  exit 1
fi

echo "✅ Using virtual environment: $VENV_PATH"

# ---- activate venv ----
if [ -f "$VENV_PATH/Scripts/activate" ]; then
  source "$VENV_PATH/Scripts/activate"
else
  source "$VENV_PATH/bin/activate"
fi

# ---- go to Django project ----
cd "$BASE_DIR/abhyas_academy"

# ---- ensure .env ----
if [ ! -f ".env" ]; then
  if [ -f ".env.example" ]; then
    echo "📄 Creating .env from example"
    cp .env.example .env
  else
    echo "📄 Creating default .env"
    echo -e "DEBUG=True\nSECRET_KEY=django-insecure-dev-key" > .env
  fi
fi

# ---- install dependencies only if needed ----
echo "🔍 Checking dependencies..."

REQ_HASH_FILE=".requirements_hash"
CURRENT_HASH=$(md5sum requirements.txt | awk '{print $1}')

if [ ! -f "$REQ_HASH_FILE" ] || [ "$CURRENT_HASH" != "$(cat $REQ_HASH_FILE)" ]; then
  echo "📦 Installing/Updating dependencies..."
  python -m pip install --upgrade pip setuptools wheel
  python -m pip install -r requirements.txt
  echo "$CURRENT_HASH" > "$REQ_HASH_FILE"
else
  echo "✅ Dependencies already up to date. Skipping install."
fi

# ---- check for model changes ----
echo "🔍 Checking for model changes..."

MAKEMIGRATIONS_OUTPUT=$(python manage.py makemigrations --dry-run --check 2>&1 || true)

if echo "$MAKEMIGRATIONS_OUTPUT" | grep -q "No changes detected"; then
  echo "✅ No model changes. Skipping makemigrations."
else
  echo "🛠️ Running makemigrations..."
  python manage.py makemigrations
fi

# ---- check if migrations needed ----
echo "🔍 Checking pending migrations..."

MIGRATE_PLAN=$(python manage.py showmigrations --plan)

if echo "$MIGRATE_PLAN" | grep -q "\[ \]"; then
  echo "🛠️ Applying migrations..."
  python manage.py migrate
else
  echo "✅ No pending migrations. Skipping migrate."
fi

echo "✅ Backend ready"

# ---- start frontend ----
FRONTEND_PATH="$BASE_DIR/frontend"

echo "🚀 Starting frontend server on port 3000..."
(cd "$FRONTEND_PATH" && python -m http.server 3000 &)

# ---- start backend ----
echo ""
echo "🌐 Frontend: http://127.0.0.1:3000/"
echo "🔧 Backend:  http://127.0.0.1:8000/api/"
echo "🛠 Admin:   http://127.0.0.1:8000/admin/"
echo ""

echo "🚀 Starting Django server..."
python manage.py runserver

echo "🛑 Server stopped"