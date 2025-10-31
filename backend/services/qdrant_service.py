from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer
import logging
from typing import List, Dict, Optional
from config import settings
import uuid

logger = logging.getLogger(__name__)


class QdrantService:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY if settings.QDRANT_API_KEY else None
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        
        # Initialize CLIP model for embeddings
        self.model = SentenceTransformer('clip-ViT-B-32')
        self.embedding_dim = 512  # CLIP ViT-B/32 dimension
        
        # Create collection if not exists
        self._init_collection()
        logger.info("Qdrant service initialized")
    
    def _init_collection(self):
        """Initialize Qdrant collection"""
        try:
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]
            
            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.embedding_dim,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.info(f"Collection already exists: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error initializing collection: {str(e)}")
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate CLIP embedding for text"""
        try:
            embedding = self.model.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            return [0.0] * self.embedding_dim
    
    async def add_wardrobe_item(
        self,
        item_id: str,
        user_id: str,
        item_data: Dict
    ) -> bool:
        """Add wardrobe item to vector store"""
        try:
            # Create text representation for embedding
            text = f"{item_data.get('category', '')} {item_data.get('color', '')} {item_data.get('style', '')} {item_data.get('description', '')}"
            embedding = self.generate_embedding(text)
            
            # Create point
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "item_id": item_id,
                    "user_id": user_id,
                    **item_data
                }
            )
            
            # Upsert to Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )
            
            logger.info(f"Added item {item_id} to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error adding item to Qdrant: {str(e)}")
            return False
    
    async def search_similar_items(
        self,
        query: str,
        user_id: str,
        limit: int = 10,
        filters: Optional[Dict] = None
    ) -> List[Dict]:
        """Search for similar wardrobe items"""
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)
            
            # Build filter
            search_filter = Filter(
                must=[
                    FieldCondition(
                        key="user_id",
                        match=MatchValue(value=user_id)
                    )
                ]
            )
            
            # Add additional filters
            if filters:
                if filters.get('category'):
                    search_filter.must.append(
                        FieldCondition(
                            key="category",
                            match=MatchValue(value=filters['category'])
                        )
                    )
                if filters.get('occasion'):
                    search_filter.must.append(
                        FieldCondition(
                            key="occasion",
                            match=MatchValue(value=filters['occasion'])
                        )
                    )
            
            # Search
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=search_filter,
                limit=limit
            )
            
            # Extract payloads
            items = []
            for result in results:
                item = result.payload
                item['score'] = result.score
                items.append(item)
            
            logger.info(f"Found {len(items)} similar items")
            return items
            
        except Exception as e:
            logger.error(f"Error searching items: {str(e)}")
            return []
    
    async def delete_item(self, item_id: str) -> bool:
        """Delete item from vector store"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="item_id",
                            match=MatchValue(value=item_id)
                        )
                    ]
                )
            )
            logger.info(f"Deleted item {item_id} from vector store")
            return True
        except Exception as e:
            logger.error(f"Error deleting item: {str(e)}")
            return False


# Singleton instance
qdrant_service = QdrantService()

