"""Chapter 4 demo limits. Verify model availability and evaluate before use."""
from pathlib import Path

ROAST_MODEL = "gpt-5.4"       # documented example, not a benchmark winner
CHECK_MODEL = "gpt-5.4-mini"  # resume-validity heuristic, not PDF parsing
REASONING_EFFORT = "none"    # supported by these examples; recheck on change
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_PAGE_STREAM_BYTES = 2 * 1024 * 1024
MAX_PAGES = 4
MIN_CHARS = 300
MAX_CHARS = 15000
MAX_ROLE_CHARS = 100
MAX_INPUT_TOKENS = 7000      # content budget, with a schema/framing reserve
MAX_CHECK_OUTPUT_TOKENS = 256
MAX_OUTPUT_TOKENS = 3000     # reasoning + visible output, when applicable
MAX_DEMO_CALLS = 20          # shared process lifetime; restarts reset it
DATA_DIR = Path("data")
PROMPT_VERSION = "v2-live-quotation"
