import argparse
import json

from migrateiq.knowledge import retrieve, validate_citations


def main():
    parser = argparse.ArgumentParser(description="Validate local curated guidance; does not create an Azure index")
    parser.add_argument("--validate", action="store_true", required=True)
    parser.parse_args()
    evidence = retrieve()
    validate_citations([c.id for c in evidence], evidence)
    print(json.dumps({"status": "local-validated", "count": len(evidence),
                      "azure_search_indexed": False, "version": "editorial-v1"}))


if __name__ == "__main__":
    main()
