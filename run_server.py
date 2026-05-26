"""
Run wrapper for the Flask app with stdout logging and debug/reloader enabled.

Usage:
    python run_server.py

This will show the serving info, reloader messages, debugger PIN and GET logs
in the terminal similar to the screenshot.
"""
import logging
import sys
from app import app


def configure_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)

    # Attach handlers
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(handler)

    # Ensure werkzeug (the request logger) writes to stdout
    werkzeug_logger = logging.getLogger('werkzeug')
    werkzeug_logger.setLevel(logging.INFO)
    werkzeug_logger.addHandler(handler)


if __name__ == '__main__':
    configure_logging()
    # Run the app; debug=True enables reloader and debugger PIN
    app.run(host='0.0.0.0', port=5000, debug=True)
