"""Live terminal check. Set OPENAI_API_KEY locally; calls are billed."""
import os
from pathlib import Path
from roast import create_client, roast_resume

if __name__ == "__main__":
    client = create_client(os.environ["OPENAI_API_KEY"])
    sample = Path(__file__).with_name("sample_resume.txt").read_text(encoding="utf-8")
    print(roast_resume(client, sample, "Senior Data Analyst"))
