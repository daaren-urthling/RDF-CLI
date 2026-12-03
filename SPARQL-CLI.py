#!/usr/bin/env python3

import argparse
from pathlib import Path
from rdflib import Graph, URIRef
from owlrl import DeductiveClosure, OWLRL_Semantics
import json

from ontology_checker import OntologyChecker

EXCLUDED_TTL_FILES = {
    "_RDFStudioGlobalSubjects.ttl",
}

ONTOLOGY_BASE = "https://www.microarea.it/ontology/"

OUTPUT_FORMAT = "table"  # "table" | "json"

def get_ontology_files(folder: Path):
    return [
        file
        for file in sorted(folder.rglob("*.ttl"))
        if file.name not in EXCLUDED_TTL_FILES
    ]

def load_ontology(folder: Path) -> tuple [ Graph, Graph ]:
    """Load all Turtle files found recursively in the ontology folder."""

    source_graph = Graph()

    ttl_files = get_ontology_files(folder);

    if not ttl_files:
        print(f"Warning: no .ttl files found in {folder}")

    for file in ttl_files:
        try:
            source_graph.parse(file, format="turtle")
        except Exception as exc:
            print(f"Error loading {file}: {exc}")

    inferred_graph = Graph()

    for prefix, namespace in source_graph.namespaces():
        inferred_graph.bind(prefix, namespace)

    for triple in source_graph:
        inferred_graph.add(triple)

    DeductiveClosure(OWLRL_Semantics).expand(inferred_graph)

    return source_graph, inferred_graph 

def load_query(filename: str) -> str | None:
    """Load a SPARQL query from a file."""

    path = Path(filename)

    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Unable to load query: {exc}")
        return None

def format_value(graph: Graph, value) -> str:
    if value is None:
        return ""

    if isinstance(value, URIRef):
        try:
            return graph.namespace_manager.normalizeUri(value)
        except Exception:
            pass

    return str(value)

def run_query(graph: Graph, query: str):
    """Execute a SPARQL query and print the result."""

    try:
        result = graph.query(query)
    except Exception as exc:
        print(f"\nSPARQL error: {exc}\n")
        return

    # ASK
    if result.type == "ASK":
        if OUTPUT_FORMAT == "json":
            # print(result.serialize(format="json").decode("utf-8"))            
            print(json.dumps({"result": bool(result.askAnswer)}, indent=2))
        else:
            print(f"\n{result.askAnswer}\n")
        return

    # CONSTRUCT / DESCRIBE
    if result.type in ("CONSTRUCT", "DESCRIBE"):
        if OUTPUT_FORMAT == "json":
            # print(result.serialize(format="json").decode("utf-8"))            
            print(result.graph.serialize(format="json-ld"))
        else:
            print(result.graph.serialize(format="turtle"))
        return

    # SELECT
    headers = [str(v) for v in result.vars]

    if OUTPUT_FORMAT == "json":
        rows = [
            {
                header: format_value(graph, value)
                for header, value in zip(headers, row)
            }
            for row in result
        ]

        # print(result.serialize(format="json").decode("utf-8"))            
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return

    # TABLE
    print()

    header = " | ".join(headers)

    print(header)
    print("-" * max(40, len(header)))

    count = 0

    for row in result:
        print(
            " | ".join(
                format_value(graph, value)
                for value in row
            )
        )
        count += 1

    print(f"\n{count} result(s)\n")

def print_prefixes(graph: Graph):
    """Print all namespaces known by the graph."""

    print()

    for prefix, namespace in sorted(
        graph.namespaces(),
        key=lambda item: item[0] or ""
    ):
        print(f"{prefix}: {namespace}")

    print()

def print_help():
    """Print CLI help."""

    print()
    print("Enter a SPARQL query.")
    print("Type 'go' on a separate line to execute it.")
    print()
    print("Commands:")
    print("  /?                     Show this help")
    print("  /check                 Check ontology consistency")
    print("  /prefixes              Show known RDF prefixes")
    print("  /reload                Reload ontology from TTL files")    
    print("  /load <file.rq>        Load a query from file")
    print("  /last                  Reload the last executed query")
    print("  /output [table | json] Query output format (default: table)")
    print("  /quit                  Exit")
    print()

def print_banner(folder: Path, source_graph: Graph, inferred_graph: Graph):
    """Print CLI information."""

    print()
    print("=" * 60)
    print(" SPARQL CLI")
    print("=" * 60)
    print(f" Ontology : {folder.resolve()}")
    print(f" Triples  : {len(inferred_graph):,} (inferred {len(inferred_graph) - len(source_graph):,})")
    print("=" * 60)
    print()

def main():
    global OUTPUT_FORMAT
    parser = argparse.ArgumentParser(
        description="Simple SPARQL CLI for Turtle ontologies"
    )

    parser.add_argument(
        "folder",
        type=Path,
        help="Folder containing the ontology .ttl files",
    )

    args = parser.parse_args()

    if not args.folder.is_dir():
        parser.error(f"Folder does not exist: {args.folder}")

    source_graph, inferred_graph = load_ontology(args.folder)

    print_banner(args.folder, source_graph, inferred_graph)

    buffer: list[str] = []
    last_query: str | None = None

    while True:
        try:
            prompt = "sparql> " if not buffer else "   ...> "
            line = input(prompt)

        except (EOFError, KeyboardInterrupt):
            print()
            break

        stripped = line.strip()

        # ---------------------------------------------
        # Commands
        # ---------------------------------------------

        if stripped.startswith("/"):
            command, *command_args = stripped.split(maxsplit=1)

            # /quit
            if command == "/quit":
                break

            # /output
            if command == "/output":
                if not command_args:
                    print("Usage: /output [table | json]")
                    continue

                if command_args[0] == "json":
                    OUTPUT_FORMAT = "json"
                elif command_args[0] == "table":
                    OUTPUT_FORMAT = "table"
                else:
                    print("Usage: /output [table | json]")
                continue

            # /?
            if command == "/?":
                print_help()
                continue            
            
            if command == "/prefixes":
                print_prefixes(inferred_graph)
                continue

            if command == "/check":
                OntologyChecker(args.folder, source_graph, inferred_graph).check()
                continue

            if command == "/reload":
                print("Reloading ontology...")

                source_graph, inferred_graph = load_ontology(args.folder)

                print(f"Ontology reloaded: {len(inferred_graph):,} triples ({len(inferred_graph) - len(source_graph):,} inferred).")
                continue

            # /load <file.rq>
            if command == "/load":
                if not command_args:
                    print("Usage: /load <file.rq>")
                    continue

                query = load_query(command_args[0])

                if query is not None:
                    buffer = query.splitlines()

                    print()
                    print(query)
                    print()
                    print("Query loaded. Type 'go' to execute.")

                continue

            # /last
            if command == "/last":
                if last_query is None:
                    print("No previous query.")
                    continue

                buffer = last_query.splitlines()

                print()
                print(last_query)
                print()
                print("Last query loaded. Type 'go' to execute.")

                continue

            print(f"Unknown command: {command}")
            continue

        # ---------------------------------------------
        # Execute query
        # ---------------------------------------------

        if stripped.lower() == "go":
            query = "\n".join(buffer).strip()

            if not query:
                print("No query entered.")
                continue

            # Save before execution.
            # In this way /last also works if the query
            # contains a SPARQL error.
            last_query = query

            run_query(inferred_graph, query)

            buffer.clear()
            continue

        # ---------------------------------------------
        # Add line to the current query
        # ---------------------------------------------

        buffer.append(line)


if __name__ == "__main__":
    main()