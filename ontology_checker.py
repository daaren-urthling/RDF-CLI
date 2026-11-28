from pathlib import Path

from rdflib import Graph, RDF, OWL, URIRef


class OntologyChecker:

    ONTOLOGY_BASE = "https://www.microarea.it/ontology/"

    EXCLUDED_TTL_FILES = {
        "_RDFStudioGlobalSubjects.ttl",
    }

    def __init__(self, folder: Path, source_graph: Graph, inferred_graph: Graph):
        self.folder = folder
        self.inferred_graph = inferred_graph
        self.source_graph = source_graph

    def check(self):
        """Run all ontology checks."""

        print()
        print("Checking ontology...")
        print()

        errors = 0
        warnings = 0

        warnings += self.check_duplicate_triples(self.source_graph)
        errors += self.check_disjoint_types(self.inferred_graph)
        warnings += self.check_dangling_references(self.source_graph)

        print("-" * 60)

        if errors == 0 and warnings == 0:
            print("Check completed: no issues found.")
        else:
            print(
                f"Check completed: "
                f"{errors} error(s), {warnings} warning(s)."
            )

        print()

    def check_duplicate_triples(self, graph: Graph) -> int:
        """Check triples declared in more than one TTL file."""

        print("Checking duplicate triples...")

        warnings = 0
        seen = {}

        for file in self._ontology_files():
            temp_graph = Graph()

            try:
                temp_graph.parse(file, format="turtle")

            except Exception as exc:
                print()
                print(f"ERROR: Unable to parse {file}")
                print(f"       {exc}")
                continue

            for triple in temp_graph:

                if triple in seen:
                    subject, predicate, obj = triple

                    print()
                    print("WARNING: Duplicate triple")
                    print(f"  Subject   : {self._format(subject)}")
                    print(f"  Predicate : {self._format(predicate)}")
                    print(f"  Object    : {self._format(obj)}")
                    print(f"  File      : {file}")
                    print(f"  Already in: {seen[triple]}")

                    warnings += 1

                else:
                    seen[triple] = file

        if warnings == 0:
            print("  OK")

        print()

        return warnings

    def check_disjoint_types(self, graph: Graph) -> int:
        """Check resources explicitly assigned to disjoint classes."""

        print("Checking disjoint types...")

        errors = 0
        disjoint = set()

        for class1, _, class2 in graph.triples(
            (None, OWL.disjointWith, None)
        ):
            disjoint.add((class1, class2))
            disjoint.add((class2, class1))

        for subject in set(graph.subjects(RDF.type, None)):

            types = set(
                graph.objects(subject, RDF.type)
            )

            reported = set()

            for type1 in types:
                for type2 in types:

                    if type1 == type2:
                        continue

                    if (type1, type2) not in disjoint:
                        continue

                    pair = frozenset((type1, type2))

                    if pair in reported:
                        continue

                    reported.add(pair)

                    print()
                    print("ERROR: Disjoint types")
                    print(f"  Resource : {self._format(subject)}")
                    print(f"  Type     : {self._format(type1)}")
                    print(f"  Type     : {self._format(type2)}")

                    errors += 1

        if errors == 0:
            print("  OK")

        print()

        return errors

    def check_dangling_references(self, graph: Graph) -> int:
        """Check internal URI objects that are not declared."""

        print("Checking dangling references...")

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
            if not uri.startswith(self.ONTOLOGY_BASE):
                continue

            # Ignore namespace URIs
            if uri.endswith("#"):
                continue

            # Ignore ontology URIs
            if obj in ontologies:
                continue

            # Resource exists
            if obj in subjects:
                continue

            print()
            print("WARNING: Dangling reference")
            print(f"  Object : {self._format(obj)}")

            warnings += 1

        if warnings == 0:
            print("  OK")

        print()

        return warnings

    def _ontology_files(self):
        """Return TTL files belonging to the actual ontology."""

        return [
            file
            for file in sorted(self.folder.rglob("*.ttl"))
            if file.name not in self.EXCLUDED_TTL_FILES
        ]

    def _format(self, value) -> str:
        """Format RDF values using prefixes when possible."""

        if value is None:
            return ""

        if isinstance(value, URIRef):
            try:
                return self.inferred_graph.namespace_manager.normalizeUri(value)
            except Exception:
                pass

        return str(value)