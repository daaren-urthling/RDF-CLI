from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import torch
from rdflib import Graph, Literal, Namespace, RDF, URIRef


@dataclass
class SemanticResult:
    index: int
    qname: str
    score: float
    concept: dict[str, Any]


class Embeddings:
    """
    Crea, salva, carica e interroga un indice semantico costruito
    a partire dall'ontologia RDF di Mago.

    L'associazione tra embedding e concetto è basata sull'indice:

        embeddings[0] <-> concepts[0]
        embeddings[1] <-> concepts[1]
        ...
    """

    INDEX_VERSION = 1

    def __init__(
        self,
        graph: Graph,
        model_name: str = "Qwen/Qwen3-Embedding-0.6B",
        output_dir: str | Path = ".",
        index_name: str = "mago_embeddings",
        device: str | None = None,
        cache_folder: str | Path | None = None,
    ):
        self.graph = graph
        self.model_name = model_name

        self.output_dir = Path(output_dir)
        self.index_name = index_name

        self.embeddings_path = (
            self.output_dir / f"{self.index_name}.npz"
        )

        self.concepts_path = (
            self.output_dir / f"{self.index_name}.json"
        )

        self.device = device or self._detect_device()

        self.cache_folder = (
            str(cache_folder)
            if cache_folder is not None
            else None
        )

        self.model = None
        self.embeddings: np.ndarray | None = None
        self.concepts: list[dict[str, Any]] = []
        self.metadata: dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Device e modello
    # ------------------------------------------------------------------

    @staticmethod
    def _detect_device() -> str:
        if torch.cuda.is_available():
            return "cuda"

        return "cpu"

    def _load_model(self):
        """
        Carica il modello solo quando serve.

        Questo evita di caricare Qwen all'avvio di rdf-cli se non viene
        eseguito /embeddings o /semantic.
        """

        if self.model is None:
            print(
                f"Loading embedding model {self.model_name}...",
                flush=True
            )

            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(
                self.model_name,
                device=self.device,
                cache_folder=self.cache_folder,
            )

            print("Embedding model loaded.", flush=True)

        return self.model

    # ------------------------------------------------------------------
    # Estrazione dei concetti RDF
    # ------------------------------------------------------------------

    def _compact_uri(self, uri):
        if uri is None:
            return None

        return uri.n3(self.graph.namespace_manager)


    def create_concepts(
        self,
    ) -> list[dict[str, Any]]:
        """
        Estrae i Field e il relativo DBT dal grafo RDF.

        """

        MAGO = self._get_namespace("mago")

        concepts: list[dict[str, Any]] = []

        fields = sorted(
            self.graph.subjects(RDF.type, MAGO.Field),
            key=str,
        )

        for field_uri in fields:
            dbt_uri = self.graph.value(
                field_uri,
                MAGO.isFieldOf,
            )

            field_name = self._literal_value(
                field_uri,
                MAGO.columnName,
            )

            field_description = self._literal_value(
                field_uri,
                MAGO.description,
            )

            field_labels = self._literal_values(
                field_uri,
                MAGO.label,
            )

            dbt_name = None
            dbt_description = None
            dbt_labels: list[dict[str, str | None]] = []

            if isinstance(dbt_uri, URIRef):
                dbt_name = self._literal_value(
                    dbt_uri,
                    MAGO.title,
                )

                dbt_description = self._literal_value(
                    dbt_uri,
                    MAGO.description,
                )

                dbt_labels = self._literal_values(
                    dbt_uri,
                    MAGO.label,
                )

            concept = {
                "uri": str(field_uri),
                "qname": self._compact_uri(field_uri),
                "type": "Field",
                "name": field_name,
                "description": field_description,
                "labels": field_labels,
                "dbt": {
                    "uri": str(dbt_uri) if dbt_uri else None,
                    "qname": self._compact_uri(dbt_uri) if dbt_uri else None,
                    "name": dbt_name,
                    "description": dbt_description,
                    "labels": dbt_labels,
                },
            }

            concept["embedding_text"] = (
                self._build_embedding_text(concept)
            )

            concepts.append(concept)

        self.concepts = concepts
        return concepts

    def _literal_value(
        self,
        subject: URIRef,
        predicate: URIRef,
    ) -> str | None:
        value = self.graph.value(subject, predicate)

        if value is None:
            return None

        return str(value)

    def _literal_values(
        self,
        subject: URIRef,
        predicate: URIRef,
    ) -> list[dict[str, str | None]]:
        values: list[dict[str, str | None]] = []

        for value in self.graph.objects(subject, predicate):
            if isinstance(value, Literal):
                values.append(
                    {
                        "value": str(value),
                        "language": value.language,
                    }
                )
            else:
                values.append(
                    {
                        "value": str(value),
                        "language": None,
                    }
                )

        return values

    # ------------------------------------------------------------------
    # Testo indicizzato
    # ------------------------------------------------------------------

    @staticmethod
    def _build_embedding_text(
        concept: dict[str, Any],
    ) -> str:
        """
        Costruisce il testo usato per generare l'embedding.

        Le label vengono incluse anche nell'embedding, ma rimangono
        separate nel JSON per una futura ricerca lessicale.
        """

        parts: list[str] = []

        name = concept.get("name")
        description = concept.get("description")

        if name:
            parts.append(f"Field: {name}.")

        if description:
            parts.append(
                f"Field description: {description}."
            )

        labels = concept.get("labels", [])

        if labels:
            label_text = ", ".join(
                item["value"]
                for item in labels
                if item.get("value")
            )

            if label_text:
                parts.append(f"User interface labels: {label_text}.")

        dbt = concept.get("dbt") or {}

        if dbt.get("name"):
            parts.append(f"Entity: {dbt['name']}.")

        if dbt.get("description"):
            parts.append(
                f"Entity description: {dbt['description']}."
            )

        dbt_labels = dbt.get("labels", [])

        if dbt_labels:
            dbt_label_text = ", ".join(
                item["value"]
                for item in dbt_labels
                if item.get("value")
            )

            if dbt_label_text:
                parts.append(
                    f"Entity user interface labels: "
                    f"{dbt_label_text}."
                )

        return " ".join(parts)

    # ------------------------------------------------------------------
    # Generazione
    # ------------------------------------------------------------------

    def _get_namespace(self, prefix: str) -> Namespace:
        namespaces = dict(self.graph.namespaces())

        if prefix not in namespaces:
            raise ValueError(
                f"Namespace '{prefix}' non definito nel grafo RDF."
            )

        return Namespace(str(namespaces[prefix]))

    def create(
        self,
        batch_size: int = 16,
        show_progress_bar: bool = True,
    ) -> tuple[np.ndarray, list[dict[str, Any]]]:
        """
        Estrae i concetti dall'ontologia e genera gli embedding.
        """

        concepts = self.create_concepts()

        if not concepts:
            raise ValueError(
                "Nessun concetto indicizzabile trovato "
                "nell'ontologia."
            )

        texts = [
            concept["embedding_text"]
            for concept in concepts
        ]

        empty_indexes = [
            index
            for index, text in enumerate(texts)
            if not text.strip()
        ]

        if empty_indexes:
            raise ValueError(
                "Alcuni concetti non hanno testo indicizzabile: "
                f"{empty_indexes[:10]}"
            )

        model = self._load_model()

        embeddings = model.encode_document(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        self.embeddings = np.asarray(
            embeddings,
            dtype=np.float32,
        )

        self._validate_alignment()

        self.metadata = self._create_metadata()

        return self.embeddings, self.concepts

    # ------------------------------------------------------------------
    # Salvataggio
    # ------------------------------------------------------------------

    def save(self) -> tuple[Path, Path]:
        """
        Salva la matrice degli embedding nel file NPZ e il manifest
        dei concetti nel file JSON.
        """

        if self.embeddings is None:
            raise RuntimeError(
                "Gli embedding non sono stati generati."
            )

        if not self.concepts:
            raise RuntimeError(
                "I concetti non sono stati generati."
            )

        self._validate_alignment()

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        np.savez_compressed(
            self.embeddings_path,
            embeddings=self.embeddings,
        )

        manifest = {
            "metadata": self.metadata,
            "concepts": [
                {
                    "index": index,
                    **concept,
                }
                for index, concept in enumerate(self.concepts)
            ],
        }

        with self.concepts_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                manifest,
                file,
                ensure_ascii=False,
                indent=2,
            )

        return self.embeddings_path, self.concepts_path

    def create_and_save(
        self,
        batch_size: int = 16,
        show_progress_bar: bool = True,
    ) -> tuple[Path, Path]:
        self.create(
            batch_size=batch_size,
            show_progress_bar=show_progress_bar,
        )

        return self.save()

    # ------------------------------------------------------------------
    # Caricamento
    # -----------------------------------------------------------------------

    def load(self) -> None:
        """
        Carica NPZ e JSON e verifica la coerenza dell'indice.
        """

        if not self.embeddings_path.exists():
            raise FileNotFoundError(
                f"File embedding non trovato: "
                f"{self.embeddings_path}"
            )

        if not self.concepts_path.exists():
            raise FileNotFoundError(
                f"File dei concetti non trovato: "
                f"{self.concepts_path}"
            )

        with np.load(self.embeddings_path) as data:
            self.embeddings = np.asarray(
                data["embeddings"],
                dtype=np.float32,
            )

        with self.concepts_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            manifest = json.load(file)

        self.metadata = manifest.get("metadata", {})
        self.concepts = manifest.get("concepts", [])

        stored_model = self.metadata.get("model")

        if not stored_model:
            raise ValueError(
                "Il JSON non contiene il nome del modello."
            )

        if stored_model != self.model_name:
            raise ValueError(
                "Il modello configurato non coincide con quello "
                "usato per generare gli embedding. "
                f"Configurato: {self.model_name}. "
                f"Indice: {stored_model}."
            )

        self._validate_alignment()
        self._validate_indexes()

    # ------------------------------------------------------------------
    # Ricerca semantica
    # ------------------------------------------------------------------

    def semantic_search(
        self,
        query: str,
        top_k: int = 10,
        min_score: float | None = None,
    ) -> list[SemanticResult]:
        """
     sull'indice caricato.

        Se l'indice non è ancora in memoria, viene caricato dai file.
        """

        query = query.strip()

        if not query:
            raise ValueError(
                "Il testo della ricerca semantica è vuoto."
            )

        if self.embeddings is None or not self.concepts:
            self.load()

        assert self.embeddings is not None

        model = self._load_model()

        query_embedding = model.encode_query(
            query,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32,
        )

        if query_embedding.ndim != 1:
            query_embedding = query_embedding.reshape(-1)

        if query_embedding.shape[0] != self.embeddings.shape[1]:
            raise ValueError(
                "La dimensione dell'embedding della query non coincide con quella dell'indice. "
                f"Query: {query_embedding.shape[0]}. "
                f"Indice: {self.embeddings.shape[1]}."
            )

        # Gli embedding sono normalizzati: il prodotto scalare
        # equivale alla cosine similarity.
        scores = self.embeddings @ query_embedding

        top_k = max(
            1,
            min(top_k, len(self.concepts)),
        )

        best_indexes = np.argsort(scores)[::-1][:top_k]

        results: list[SemanticResult] = []

        for index_value in best_indexes:
            index = int(index_value)
            score = float(scores[index])

            if min_score is not None and score < min_score:
                continue

            concept = self.concepts[index]

            results.append(
                SemanticResult(
                    index=index,
                    qname=concept["qname"],
                    score=score,
                    concept=concept,
                )
            )

        return results

    # ------------------------------------------------------------------
    # Metadata e validazione
    # ------------------------------------------------------------------

    def _create_metadata(self) -> dict[str, Any]:
        assert self.embeddings is not None

        return {
            "index_version": self.INDEX_VERSION,
            "model": self.model_name,
            "device_used_for_generation": self.device,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "normalized": True,
            "dtype": str(self.embeddings.dtype),
            "concept_count": len(self.concepts),
            "embedding_dimension": int(
                self.embeddings.shape[1]
            ),
            "concepts_hash": self._concepts_hash(),
        }

    def _concepts_hash(self) -> str:
        content = [
            {
                "uri": concept["uri"],
                "embedding_text": concept["embedding_text"],
            }
            for concept in self.concepts
        ]

        serialized = json.dumps(
            content,
            ensure_ascii=False,
            sort_keys=True,
        ).encode("utf-8")

        return hashlib.sha256(serialized).hexdigest()

    def _validate_alignment(self) -> None:
        if self.embeddings is None:
            raise RuntimeError(
                "La matrice degli embedding non è disponibile."
            )

        if self.embeddings.ndim != 2:
            raise ValueError(
                "La matrice degli embedding deve avere due dimensioni."
            )

        if len(self.concepts) != self.embeddings.shape[0]:
            raise ValueError(
                "Il numero dei concetti non coincide con il numero "
                "degli embedding. "
                f"Concetti: {len(self.concepts)}. "
                f"Embedding: {self.embeddings.shape[0]}."
            )

    def _validate_indexes(self) -> None:
        for expected_index, concept in enumerate(self.concepts):
            stored_index = concept.get("index")

            if stored_index != expected_index:
                raise ValueError(
                    "Indice non coerente nel JSON: "
                    f"atteso {expected_index}, "
                    f"trovato {stored_index}."
                )