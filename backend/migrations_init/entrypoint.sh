#!/bin/bash
set -e

echo "-----------------------------------------"
echo "Starting Database Migrations"
echo "-----------------------------------------"

echo "Applying alembic migrations..."
cd /app/app && alembic upgrade head

echo "-----------------------------------------"
echo "Migrations finished successfully!"
echo "-----------------------------------------"
