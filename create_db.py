#!/usr/bin/env python3
"""
Create the database with correct schema
"""
from app import app, db

if __name__ == "__main__":
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        print("Database created successfully with correct schema!")