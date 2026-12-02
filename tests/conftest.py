import os
from dotenv import load_dotenv

load_dotenv()

test_url = os.getenv("TEST_DATABASE_URL")
if not test_url:
    raise RuntimeError("TEST_DATABASE_URL is not set. Tests must not run against the development database.")

os.environ["DATABASE_URL"] = test_url