#!/usr/bin/env python3

import argparse
from pathlib import Path
from rdflib import Graph, URIRef

EXCLUDED_TTL_FILES = {
    "_RDFStudioGlobalSubjects.ttl",
}

ONTOLOGY_BASE = "https://www.microarea.it/ontology/"

def get_ontology_files(folder: Path):
    return [
        file
        for file in sorted(folder.rglob("*.ttl"))
        if file.name not in EXCLUDED_TTL_FILES
    ]

def load_ontology(folder: Path) -> Graph:
    """Load all Turtle files found recursively in the ontology folder."""

    graph = Graph()

    ttl_files = get_ontology_files(folder);

    if not ttl_files:
        print(f"Warning: no .ttl files found in {folder}")

    for file in ttl_files:
        try:
            graph.parse(file, format="turtle")
        except Exception as exc:
            print(f"Error loading {file}: {exc}")

    return graph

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

    print()

    # ASK
    if result.type == "ASK":
        print(result.askAnswer)
        print()
        return

    # CONSTRUCT / DESCRIBE
    if result.type in ("CONSTRUCT", "DESCRIBE"):
        print(result.graph.serialize(format="turtle"))
        return

    # SELECT
    headers = [str(v) for v in result.vars]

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

from pathlib import Path

from rdflib import Graph, RDF, OWL


def check_ontology(folder: Path, graph: Graph):
    """Run ontology consistency checks."""

    print()
    print("Checking ontology...")
    print()

    errors = 0
    warnings = 0

    warnings += check_duplicate_triples(folder)
    errors += check_disjoint_types(graph)
    warnings += check_undeclared_objects(graph)

    print("-" * 60)

    if errors == 0 and warnings == 0:
        print("Check completed: no issues found.")
    else:
        print(
            f"Check completed: "
            f"{errors} error(s), {warnings} warning(s)."
        )

    print()


def check_duplicate_triples(folder: Path) -> int:
    """Check for triples defined in more than one TTL file."""

    print("Checking duplicate triples...")

    warnings = 0
    seen = {}

    for file in get_ontology_files(folder):
        temp_graph = Graph()

        try:
            temp_graph.parse(file, format="turtle")
        except Exception as exc:
            print(f"ERROR: Unable to parse {file}")
            print(f"       {exc}")
            continue

        for triple in temp_graph:
            if triple in seen:
                subject, predicate, obj = triple

                print()
                print("WARNING: Duplicate triple")
                print(f"  Subject   : {format_value(temp_graph, subject)}")
                print(f"  Predicate : {format_value(temp_graph, predicate)}")
                print(f"  Object    : {format_value(temp_graph, obj)}")
                print(f"  File      : {file}")
                print(f"  Already in: {seen[triple]}")

                warnings += 1

            else:
                seen[triple] = file

    if warnings == 0:
        print("  OK")

    print()

    return warnings


def check_disjoint_types(graph: Graph) -> int:
    """Check resources having types declared as owl:disjointWith."""

    print("Checking disjoint types...")

    errors = 0

    # Build a set of disjoint class pairs.
    # Store both directions because owl:disjointWith is symmetric.
    disjoint = set()

    for class1, _, class2 in graph.triples(
        (None, OWL.disjointWith, None)
    ):
        disjoint.add((class1, class2))
        disjoint.add((class2, class1))

    # Check the rdf:type values of every resource.
    for subject in set(graph.subjects(RDF.type, None)):
        types = set(graph.objects(subject, RDF.type))

        reported = set()

        for type1 in types:
            for type2 in types:
                if type1 == type2:
                    continue

                if (type1, type2) not in disjoint:
                    continue

                # Avoid reporting A/B and B/A twice.
                pair = frozenset((type1, type2))

                if pair in reported:
                    continue

                reported.add(pair)

                print()
                print("ERROR: Disjoint types")
                print(f"  Resource : {format_value(graph, subject)}")
                print(f"  Type     : {format_value(graph, type1)}")
                print(f"  Type     : {format_value(graph, type2)}")

                errors += 1

    if errors == 0:
        print("  OK")

    print()

    return errors

def check_undeclared_objects(graph: Graph) -> int:
    """Check internal URI objects that are never declared as subjects."""

    print("Checking undeclared objects...")

    warnings = 0

    subjects = set(graph.subjects())

    ontologies = set(
            graph.subjects(RDF.type, OWL.Ontology)
        )

    for obj in set(graph.objects()):

        if not isinstance(obj, URIRef):
            continue

        uri = str(obj)

        # Ignore external resources
        if not uri.startswith(ONTOLOGY_BASE):
            continue

        # Ignore namespace URIs
        if uri.endswith("#"):
            continue
            
        # Ignore ontology URIs used, for example, by owl:imports
        if obj in ontologies:
            continue

        # Resource has a declaration
        if obj in subjects:
            continue

        print()
        print("WARNING: Undeclared object")
        print(
            f"  Object : {format_value(graph, obj)}"
        )

        warnings += 1

    if warnings == 0:
        print("  OK")

    print()

    return warnings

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
    print("  /?                Show this help")
    print("  /check            Check ontology consistency")
    print("  /prefixes         Show known RDF prefixes")
    print("  /reload           Reload ontology from TTL files")    
    print("  /load <file.rq>   Load a query from file")
    print("  /last             Reload the last executed query")
    print("  /quit             Exit")
    print()

def print_banner(folder: Path, graph: Graph):
    """Print CLI information."""

    print()
    print("=" * 60)
    print(" SPARQL CLI")
    print("=" * 60)
    print(f" Ontology : {folder.resolve()}")
    print(f" Triples  : {len(graph):,}")
    print("=" * 60)
    print()

def main():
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

    graph = load_ontology(args.folder)

    print_banner(args.folder, graph)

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

            # /?
            if command == "/?":
                print_help()
                continue            
            
            if command == "/prefixes":
                print_prefixes(graph)
                continue

            if command == "/check":
                check_ontology(args.folder, graph)
                continue

            if command == "/reload":
                print("Reloading ontology...")

                graph = load_ontology(args.folder)

                print(f"Ontology reloaded: {len(graph):,} triples.")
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

            run_query(graph, query)

            buffer.clear()
            continue

        # ---------------------------------------------
        # Add line to the current query
        # ---------------------------------------------

        buffer.append(line)


if __name__ == "__main__":
    main()