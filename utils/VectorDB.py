import chromadb
import logging
from sentence_transformers import SentenceTransformer
from utils.vector_result import Vector_Result
from utils.timer import Timer

logger = logging.getLogger(__name__)


class VectorDB:
    def __init__(self,collection_name:str,model_name = "all-MiniLM-L6-v2",BASE_DIR="./vector_db"):
        self.chroma_client = chromadb.PersistentClient(path=BASE_DIR)
        self.collection_name = collection_name
        self.collection = self.chroma_client.get_or_create_collection(collection_name)
        self.model = SentenceTransformer(model_name)
    
    def create_embeddings(self,text:str):
        """Create embeddings for the given text and store in the collection."""
        return self.model.encode(text).tolist()

    @Timer()
    def add_data(self,unique_id:str,text:str,metadata:dict = {}):
        """Add data to the collection with embeddings."""
        try:
            _ ,data, _ = self.fetch_by_unique_id(unique_id=unique_id)
            # Removed verbose debug logging to save space
            if len(data or []) > 0:
                # Changed to debug since this happens frequently during normal operations
                logger.debug(f"Data with unique_id {unique_id} already exists. Skipping addition.")
                return False,"Data already exists."
            embedding = self.create_embeddings(text)
            self.collection.add(
                documents=[text],
                metadatas=[metadata],
                ids=[unique_id],
                embeddings=[embedding]
            )
            return True,"Data added successfully."
        except Exception as e:
            logger.error(f"Error adding data: {e}")
            return False, "Internal Server Error."
    @Timer()
    def delete_data(self,unique_id:str):
        """Delete data from the collection by unique ID."""
        try:
            self.collection.delete(ids=[unique_id])
            return True,"Data deleted successfully."
        except Exception as e:
            logger.error(f"Error deleting data: {e}")
            return False, "Internal Server Error."

    @Timer()
    def fetch_by_unique_id(self,unique_id:str):
        """Fetch data from the collection by unique ID."""
        try:
            results = self.collection.get(ids=[unique_id])
            return True,self._reframe_results(results) if results else results
        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            return False, "Internal Server Error."
    @Timer()
    def fetch_by_similarity(self,text:str,top_k:int = 5,where:dict = None):
        """Fetch data from the collection by similarity search."""
        try:
            embedding = self.create_embeddings(text)
            results = self.collection.query(
                query_embeddings=[embedding],
                n_results=top_k,
                where= where
            )
            return True,self._reframe_results(results) if results else results
        except Exception as e:
            logger.error(f"Error fetching data by similarity: {e}")
            return False, "Internal Server Error."
    @Timer()
    def fetch_by_metadata(self,results:dict,where:dict):
        """Fetch data from the collection by metadata."""
        try:
            results = self.collection.query(
                n_results=results,
                where=where,
            )
            return True,self._reframe_results(results) if results else results
        except Exception as e:
            logger.error(f"Error fetching data by metadata: {e}")
            return False, "Internal Server Error."

    @Timer()   
    def update_data(self,unique_id:str,text:str = None,metadata:dict = None):
        """Update data in the collection by unique ID."""
        try:
            embedding = self.create_embeddings(text)
            self.collection.update(
                ids=[unique_id],
                documents=[text],
                metadatas=[metadata],
                embeddings=[embedding]
            )
            return True,"Data updated successfully."
        except Exception as e:
            logger.error(f"Error updating data: {e}")
            return False, "Internal Server Error."
    def _reframe_results(self,results:dict) -> list[Vector_Result]:
        """Reframe results into Vector_Result dataclass."""
        try:
            vector_result = []
            if type(results['ids']) != list or len(results['ids']) == 0:
                return vector_result
            if type(results['ids'][0]) == list:
                results['ids'] = results['ids'][0]
                results['documents'] = results['documents'][0]
                results['metadatas'] = results['metadatas'][0]
            for i in range(len(results['ids'])):
                vr = Vector_Result(
                    ids=results['ids'][i],
                    documents=results['documents'][i],
                    metadatas=results['metadatas'][i],
                )
                vector_result.append(vr)
            return vector_result
        except Exception as e:
            logger.error(f"Error reframing results: {e}")
            return None
        