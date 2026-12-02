"""Run the subscriptions, review and scrolling Selenium scenario."""
from pathlib import Path
import sys

if __name__ == "__main__":
    project = next(parent for parent in Path(__file__).resolve().parents if (parent / "pom.xml").is_file())
    sys.path.insert(0, str(project))
    from run_tests import main

    sys.exit(main(["selenium", "--scenario", "subscriptions", *sys.argv[1:]]))
