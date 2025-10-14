#!/bin/bash

# Upgrade pip
python -m pip install --upgrade pip

# Install Pillow first
pip install Pillow==11.3.0

# Install other dependencies
pip install -r requirements-dev.txt