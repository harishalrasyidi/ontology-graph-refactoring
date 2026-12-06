
import os
import json
import hashlib
from collections import defaultdict
from pathlib import Path

from neo4j import GraphDatabase
from dotenv import dotenv_values, load_dotenv


PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = PROJECT_DIR / "transform_config.json"


def quote_identifier(name):
    """
    Mengamankan nama label, relationship, dan property
    yang digunakan sebagai identifier Cypher.
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Nama identifier tidak boleh kosong.")

    return "`" + name.replace("`", "``") + "`"


def normalize_value(value):
    """
    Mengubah nilai menjadi representasi string untuk
    pencocokan mapping P2L.
    """
    if value is None:
        return None

    return str(value)


def value_identity(value):
    """
    Membuat representasi nilai yang mempertahankan
    perbedaan tipe, misalnya integer 1 dan string '1'.
    """
    value_type = (
        f"{type(value).__module__}."
        f"{type(value).__name__}"
    )

    if hasattr(value, "iso_format"):
        normalized = value.iso_format()
    elif hasattr(value, "isoformat"):
        normalized = value.isoformat()
    else:
        normalized = value

    try:
        serialized = json.dumps(
            normalized,
            sort_keys=True,
            ensure_ascii=False,
            default=str
        )
    except TypeError:
        serialized = str(normalized)

    return value_type + ":" + serialized


def make_node_key(property_identity, value):
    """
    Membuat ID deterministik untuk node P2N.
    Property sumber dan tipe nilai ikut membentuk identitas.
    """
    raw_identity = (
        property_identity + "|" + value_identity(value)
    )

    return hashlib.sha256(
        raw_identity.encode("utf-8")
    ).hexdigest()


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"File konfigurasi tidak ditemukan: {CONFIG_PATH}"
        )

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config.get("transformations"), list):
        raise ValueError(
            "Konfigurasi harus memiliki array 'transformations'."
        )

    config.setdefault("apply", False)
    config.setdefault("batch_size", 500)
    config.setdefault("neo4j", {})

    if config["batch_size"] < 1:
        raise ValueError("batch_size minimal bernilai 1.")

    return config


def load_environment():
    env_path = PROJECT_DIR / ".env"
    load_dotenv(env_path)

    env_values = dotenv_values(env_path)
    for name in ("NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD"):
        if not os.getenv(name) and env_values.get(f"$env:{name}") is not None:
            os.environ[name] = env_values[f"$env:{name}"]


def validate_transformation(item):
    method = item.get("method")
    property_key = item.get("property_key")

    if method not in ("P2L", "P2N"):
        raise ValueError(
            f"Metode tidak dikenal: {method}. "
            "Gunakan P2L atau P2N."
        )

    quote_identifier(property_key)

    if method == "P2L":
        mapping = item.get("value_to_label")

        if not isinstance(mapping, dict) or not mapping:
            raise ValueError(
                "P2L membutuhkan value_to_label berupa object "
                "yang berisi pemetaan nilai ke label."
            )

        for label in mapping.values():
            quote_identifier(label)

    if method == "P2N":
        quote_identifier(item.get("node_label"))
        quote_identifier(item.get("value_property"))
        quote_identifier(item.get("relationship_type"))

        if item.get("relationship_direction", "OUTGOING") not in (
            "OUTGOING",
            "INCOMING"
        ):
            raise ValueError(
                "relationship_direction harus OUTGOING atau INCOMING."
            )


def read_property_rows(tx, transformation):
    """
    Mengambil node yang memiliki property target.
    Nilai property tidak dihapus atau diubah.
    """
    property_key = quote_identifier(
        transformation["property_key"]
    )

    match_labels = transformation.get("match_labels") or None

    query = f"""
    MATCH (n)
    WHERE n.{property_key} IS NOT NULL
      AND (
          $match_labels IS NULL
          OR any(label IN labels(n) WHERE label IN $match_labels)
      )
    RETURN elementId(n) AS element_id,
           n.{property_key} AS property_value
    """

    result = tx.run(
        query,
        match_labels=match_labels
    )

    return [
        {
            "element_id": record["element_id"],
            "value": record["property_value"]
        }
        for record in result
    ]


def apply_p2l(tx, transformation, rows):
    """
    Menambahkan label berdasarkan pemetaan nilai.
    Property sumber tetap dipertahankan.
    """
    mapping = transformation["value_to_label"]

    grouped_nodes = defaultdict(list)
    unmatched = 0

    for row in rows:
        value = row["value"]

        # P2L versi awal hanya menerima nilai scalar.
        if isinstance(value, (list, dict)):
            unmatched += 1
            continue

        label = mapping.get(normalize_value(value))

        if label is None:
            unmatched += 1
            continue

        grouped_nodes[label].append(row["element_id"])

    changed = 0

    for label, element_ids in grouped_nodes.items():
        label_identifier = quote_identifier(label)

        query = f"""
        UNWIND $element_ids AS element_id
        MATCH (n)
        WHERE elementId(n) = element_id
        SET n:{label_identifier}
        RETURN count(n) AS total
        """

        result = tx.run(
            query,
            element_ids=element_ids
        ).single()

        changed += result["total"]

    return {
        "matched_nodes": changed,
        "unmatched_nodes": unmatched,
        "created_value_nodes": 0,
        "created_relationships": 0
    }


def apply_p2n(tx, transformation, rows):
    """
    Membuat atau menggunakan kembali node nilai P2N,
    lalu menghubungkannya ke node pemilik property.

    Property asli pada node pemilik tidak dihapus.
    """
    property_key = transformation["property_key"]
    property_uri = transformation.get("property_uri") or property_key

    node_label = quote_identifier(
        transformation["node_label"]
    )

    value_property = quote_identifier(
        transformation["value_property"]
    )

    relationship_type = quote_identifier(
        transformation["relationship_type"]
    )

    direction = transformation.get(
        "relationship_direction",
        "OUTGOING"
    )

    prepared_rows = []
    skipped = 0

    for row in rows:
        value = row["value"]

        # Neo4j property harus scalar atau array scalar.
        # P2N versi awal membatasi nilai menjadi scalar.
        if value is None or isinstance(value, (list, dict)):
            skipped += 1
            continue

        prepared_rows.append({
            "element_id": row["element_id"],
            "value": value,
            "node_key": make_node_key(property_uri, value)
        })

    if direction == "OUTGOING":
        relationship_pattern = (
            f"(n)-[r:{relationship_type}]->(v)"
        )
    else:
        relationship_pattern = (
            f"(n)<-[r:{relationship_type}]-(v)"
        )

    query = f"""
    UNWIND $rows AS row

    MATCH (n)
    WHERE elementId(n) = row.element_id

    MERGE (v:{node_label} {{refactor_key: row.node_key}})
    ON CREATE SET
        v.{value_property} = row.value,
        v.source_property = $property_key,
        v.source_property_uri = $property_uri

    MERGE {relationship_pattern}

    SET r.source_property = $property_key

    RETURN count(r) AS total
    """

    result = tx.run(
        query,
        rows=prepared_rows,
        property_key=property_key,
        property_uri=property_uri
    ).single()

    relationship_count = result["total"]

    return {
        "matched_nodes": len(prepared_rows),
        "unmatched_nodes": skipped,
        "created_value_nodes": None,
        "created_relationships": relationship_count
    }


def process_in_batches(session, transformation, method, batch_size):
    """
    Membaca data lalu menerapkan transformasi per batch.
    """
    read_query = f"""
    MATCH (n)
    WHERE n.{quote_identifier(transformation['property_key'])}
          IS NOT NULL
      AND (
          $match_labels IS NULL
          OR any(label IN labels(n) WHERE label IN $match_labels)
      )
    RETURN elementId(n) AS element_id,
           n.{quote_identifier(transformation['property_key'])}
           AS property_value
    """

    match_labels = transformation.get("match_labels") or None

    result = session.run(
        read_query,
        match_labels=match_labels
    )

    total_rows = 0
    total_matched = 0
    total_unmatched = 0
    total_relationships = 0

    batch = []

    def execute_batch(batch_rows):
        if method == "P2L":
            return session.execute_write(
                apply_p2l,
                transformation,
                batch_rows
            )

        return session.execute_write(
            apply_p2n,
            transformation,
            batch_rows
        )

    for record in result:
        batch.append({
            "element_id": record["element_id"],
            "value": record["property_value"]
        })

        if len(batch) >= batch_size:
            summary = execute_batch(batch)

            total_rows += len(batch)
            total_matched += summary["matched_nodes"]
            total_unmatched += summary["unmatched_nodes"]
            total_relationships += summary["created_relationships"]

            batch = []

    if batch:
        summary = execute_batch(batch)

        total_rows += len(batch)
        total_matched += summary["matched_nodes"]
        total_unmatched += summary["unmatched_nodes"]
        total_relationships += summary["created_relationships"]

    return {
        "rows_read": total_rows,
        "matched_nodes": total_matched,
        "unmatched_nodes": total_unmatched,
        "relationships_merged": total_relationships
    }


def preview_transformation(session, transformation):
    """
    Mode preview: menghitung node yang memiliki property
    tanpa mengubah graph.
    """
    property_key = quote_identifier(
        transformation["property_key"]
    )

    query = f"""
    MATCH (n)
    WHERE n.{property_key} IS NOT NULL
      AND (
          $match_labels IS NULL
          OR any(label IN labels(n) WHERE label IN $match_labels)
      )
    RETURN count(n) AS total
    """

    result = session.run(
        query,
        match_labels=transformation.get("match_labels") or None
    ).single()

    return result["total"]


def main():
    load_environment()
    config = load_config()

    for transformation in config["transformations"]:
        validate_transformation(transformation)

    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")

    if not all((uri, username, password)):
        raise EnvironmentError(
            "Atur NEO4J_URI, NEO4J_USERNAME, "
            "dan NEO4J_PASSWORD terlebih dahulu."
        )

    database = config["neo4j"].get("database", "neo4j")
    apply_changes = config["apply"]
    batch_size = config["batch_size"]

    driver = GraphDatabase.driver(
        uri,
        auth=(username, password)
    )

    try:
        driver.verify_connectivity()

        print("Koneksi Neo4j berhasil.")
        print(
            "Mode:",
            "APPLY - graph akan diubah"
            if apply_changes
            else "PREVIEW - graph tidak diubah"
        )

        with driver.session(database=database) as session:
            for index, transformation in enumerate(
                config["transformations"], start=1
            ):
                method = transformation["method"]
                property_key = transformation["property_key"]

                print("\n" + "=" * 55)
                print(f"Transformasi {index}: {method}")
                print(f"Property: {property_key}")

                if not apply_changes:
                    total = preview_transformation(
                        session,
                        transformation
                    )

                    print(
                        f"Node yang memiliki property: {total}"
                    )
                    print("Tidak ada perubahan pada graph.")
                    continue

                summary = process_in_batches(
                    session,
                    transformation,
                    method,
                    batch_size
                )

                print("Hasil eksekusi:")
                print(json.dumps(
                    summary,
                    indent=4,
                    ensure_ascii=False
                ))

        print("\nProses selesai.")

    finally:
        driver.close()


if __name__ == "__main__":
    main()
