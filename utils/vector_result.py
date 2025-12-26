
from dataclasses import dataclass


# {'ids': ['1'], 'embeddings': None, 'documents': ['This is a sample log entry.'], 'uris': None, 'included': ['metadatas', 'documents'], 'data': None, 'metadatas': [{'source': 'system', 'type': 'error'}]}
@dataclass
class Vector_Result:
    ids: str
    documents: str
    metadatas: dict