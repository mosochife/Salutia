#!/usr/bin/env bash
python3 -c "from app import create_app; create_app().run(host='0.0.0.0', port=5001, debug=True)"