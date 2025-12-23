#!/bin/bash
echo "Installing dependencies..."
python3 -m pip install -r requirements.txt

echo "Starting Bot..."
python3 bot.py
