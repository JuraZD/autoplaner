#!/bin/bash

# ═══════════════════════════════════════════════════════════════
# CLEAN PROJECT - Priprema za GitHub deployment
# ═══════════════════════════════════════════════════════════════

echo "🧹 Čišćenje projekta..."

# Navigate to project
cd ~/Desktop/development/autist-planer/

# 1. Remove database with test data
echo "📦 Brišem test bazu..."
rm -f db.sqlite3
rm -f db.sqlite3-journal

# 2. Remove Python cache
echo "🗑️  Brišem __pycache__..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -name "*.pyc" -delete
find . -name "*.pyo" -delete

# 3. Remove virtual environment (ne treba u Git)
echo "🐍 Brišem .venv..."
rm -rf .venv

# 4. Remove test commands (optional)
echo "🧪 Brišem test commands..."
rm -f planer/management/commands/generate_test_data.py
rm -f planer/management/commands/populate_data.py

# 5. Remove backup files
echo "💾 Brišem backups..."
find . -name "*.bak" -delete
find . -name "*_OLD.*" -delete
find . -name "*_BACKUP.*" -delete
find . -name "*~" -delete

# 6. Remove IDE files
echo "💻 Brišem IDE fileove..."
rm -rf .vscode
rm -rf .idea
find . -name "*.swp" -delete
find . -name "*.swo" -delete

# 7. List what remains
echo ""
echo "✅ Čišćenje gotovo!"
echo ""
echo "📁 Struktura projekta:"
tree -L 2 -I '__pycache__|*.pyc|.venv|.git' 2>/dev/null || ls -lR

echo ""
echo "📊 Statistika:"
echo "Ukupno fileova:"
find . -type f | wc -l
echo "Veličina projekta:"
du -sh .

echo ""
echo "🎯 Sljedeći koraci:"
echo "1. git status"
echo "2. git add ."
echo "3. git commit -m 'Production ready'"
echo "4. git push"