# pylint: disable=wrong-import-position
# type: ignore[attr-defined]
"""Run flask app."""

from . import create_app
import os
import newrelic.agent

# Initialize newrelic agent before importing anything else
# The newrelic config file is hardcoded because we can't import nothing
# before this :-(
newrelic.agent.initialize(f"{os.getcwd()}/newrelic.ini")


app = create_app()


if __name__ == "__main__":  # Only in dev
    app.run(host="0.0.0.0", port=8080, debug=True)  # nosec
