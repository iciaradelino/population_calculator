@echo off
REM database initialization script for windows

echo Initializing database...
python -m app.db.init_db

echo Database initialization complete!
pause


