import os

# Avoid multi-second live network scrape during pytest unless explicitly enabled.
os.environ.setdefault("ADVISOR_LIVE_INGEST", "0")
