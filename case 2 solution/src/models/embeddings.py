"""
Text embedding generation using Sentence Transformers with ChromaDB integration.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings as ChromaSettings
from loguru import logger

from ..config import settings


class EmbeddingGenerator:
    """Generate and manage text embeddings using Sentence Transformers and ChromaDB."""
    
    def __init__(self, model_name: Optional[str] = None, use_chromadb: bool = True):
        """
        Initialize EmbeddingGenerator.
        
        Args:
            model_name: Name of sentence transformer model
            use_chromadb: Whether to use ChromaDB for storage
        """
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.use_chromadb = use_chromadb
        
        logger.info(f"Loading Sentence Transformer model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        
        if self.use_chromadb:
            self._init_chromadb()
    
    def _init_chromadb(self):
        """Initialize ChromaDB client and collections."""
        chroma_dir = settings.chroma_dir
        chroma_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initializing ChromaDB at: {chroma_dir}")
        
        self.chroma_client = chromadb.PersistentClient(
            path=str(chroma_dir),
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Create or get collections
        self.user_collection = self.chroma_client.get_or_create_collection(
            name="user_preferences",
            metadata={"description": "User preference embeddings"}
        )
        
        self.property_collection = self.chroma_client.get_or_create_collection(
            name="property_characteristics",
            metadata={"description": "Property characteristic embeddings"}
        )
        
        logger.info("ChromaDB collections initialized")
    
    def generate_embeddings(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings
            batch_size: Batch size for encoding
            
        Returns:
            NumPy array of embeddings (n_texts, embedding_dim)
        """
        logger.info(f"Generating embeddings for {len(texts)} texts...")
        
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        logger.info(f"Generated embeddings shape: {embeddings.shape}")
        
        return embeddings
    
    def store_user_embeddings(self, users_df: pd.DataFrame) -> np.ndarray:
        """
        Generate and store user embeddings.
        
        Args:
            users_df: DataFrame with user data
            
        Returns:
            NumPy array of embeddings
        """
        logger.info("Generating user embeddings...")
        
        descriptions = users_df['description'].tolist()
        user_ids = users_df['user_id'].astype(str).tolist()
        
        embeddings = self.generate_embeddings(descriptions)
        
        if self.use_chromadb:
            # Clear existing data
            try:
                self.user_collection.delete(ids=user_ids)
            except:
                pass
            
            # Store in ChromaDB
            logger.info("Storing user embeddings in ChromaDB...")
            self.user_collection.add(
                ids=user_ids,
                embeddings=embeddings.tolist(),
                documents=descriptions,
                metadatas=[
                    {
                        'user_id': int(row['user_id']),
                        'budget': float(row['budget']),
                        'bedrooms': int(row['bedrooms']),
                        'bathrooms': int(row['bathrooms'])
                    }
                    for _, row in users_df.iterrows()
                ]
            )
            logger.info(f"Stored {len(user_ids)} user embeddings in ChromaDB")
        
        # Also save to numpy file for backup
        embeddings_dir = settings.embeddings_dir
        embeddings_dir.mkdir(parents=True, exist_ok=True)
        
        embeddings_path = embeddings_dir / "user_embeddings.npy"
        np.save(embeddings_path, embeddings)
        logger.info(f"Saved user embeddings to {embeddings_path}")
        
        return embeddings
    
    def store_property_embeddings(self, properties_df: pd.DataFrame) -> np.ndarray:
        """
        Generate and store property embeddings.
        
        Args:
            properties_df: DataFrame with property data
            
        Returns:
            NumPy array of embeddings
        """
        logger.info("Generating property embeddings...")
        
        descriptions = properties_df['description'].tolist()
        property_ids = properties_df['property_id'].astype(str).tolist()
        
        embeddings = self.generate_embeddings(descriptions)
        
        if self.use_chromadb:
            # Clear existing data
            try:
                self.property_collection.delete(ids=property_ids)
            except:
                pass
            
            # Store in ChromaDB
            logger.info("Storing property embeddings in ChromaDB...")
            self.property_collection.add(
                ids=property_ids,
                embeddings=embeddings.tolist(),
                documents=descriptions,
                metadatas=[
                    {
                        'property_id': int(row['property_id']),
                        'price': float(row['price']),
                        'bedrooms': int(row['bedrooms']),
                        'bathrooms': int(row['bathrooms']),
                        'living_area': float(row['living_area'])
                    }
                    for _, row in properties_df.iterrows()
                ]
            )
            logger.info(f"Stored {len(property_ids)} property embeddings in ChromaDB")
        
        # Also save to numpy file for backup
        embeddings_dir = settings.embeddings_dir
        embeddings_dir.mkdir(parents=True, exist_ok=True)
        
        embeddings_path = embeddings_dir / "property_embeddings.npy"
        np.save(embeddings_path, embeddings)
        logger.info(f"Saved property embeddings to {embeddings_path}")
        
        return embeddings
    
    def get_user_embedding(self, user_id: int) -> Optional[np.ndarray]:
        """
        Retrieve user embedding from ChromaDB.
        
        Args:
            user_id: User ID
            
        Returns:
            Embedding array or None if not found
        """
        if not self.use_chromadb:
            raise ValueError("ChromaDB not initialized")
        
        try:
            result = self.user_collection.get(
                ids=[str(user_id)],
                include=['embeddings']
            )
            
            if result['embeddings']:
                return np.array(result['embeddings'][0])
            return None
        except Exception as e:
            logger.error(f"Error retrieving user embedding: {e}")
            return None
    
    def get_property_embedding(self, property_id: int) -> Optional[np.ndarray]:
        """
        Retrieve property embedding from ChromaDB.
        
        Args:
            property_id: Property ID
            
        Returns:
            Embedding array or None if not found
        """
        if not self.use_chromadb:
            raise ValueError("ChromaDB not initialized")
        
        try:
            result = self.property_collection.get(
                ids=[str(property_id)],
                include=['embeddings']
            )
            
            if result['embeddings']:
                return np.array(result['embeddings'][0])
            return None
        except Exception as e:
            logger.error(f"Error retrieving property embedding: {e}")
            return None
    
    def find_similar_properties(self, user_id: int, top_k: int = 10) -> List[Dict]:
        """
        Find similar properties using ChromaDB similarity search.
        
        Args:
            user_id: User ID
            top_k: Number of top similar properties to return
            
        Returns:
            List of property matches with metadata
        """
        if not self.use_chromadb:
            raise ValueError("ChromaDB not initialized")
        
        user_embedding = self.get_user_embedding(user_id)
        if user_embedding is None:
            raise ValueError(f"User {user_id} not found in ChromaDB")
        
        # Query property collection
        results = self.property_collection.query(
            query_embeddings=[user_embedding.tolist()],
            n_results=top_k,
            include=['metadatas', 'distances', 'documents']
        )
        
        # Format results
        matches = []
        for i in range(len(results['ids'][0])):
            matches.append({
                'property_id': int(results['ids'][0][i]),
                'distance': float(results['distances'][0][i]),
                'similarity': 1 - float(results['distances'][0][i]),  # Convert distance to similarity
                'metadata': results['metadatas'][0][i],
                'description': results['documents'][0][i]
            })
        
        return matches
    
    def load_embeddings_from_file(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Load embeddings from saved numpy files.
        
        Returns:
            Tuple of (user_embeddings, property_embeddings)
        """
        embeddings_dir = settings.embeddings_dir
        
        user_path = embeddings_dir / "user_embeddings.npy"
        property_path = embeddings_dir / "property_embeddings.npy"
        
        if not user_path.exists() or not property_path.exists():
            raise FileNotFoundError(
                "Embedding files not found. Please generate embeddings first."
            )
        
        user_embeddings = np.load(user_path)
        property_embeddings = np.load(property_path)
        
        logger.info(f"Loaded embeddings: users={user_embeddings.shape}, properties={property_embeddings.shape}")
        
        return user_embeddings, property_embeddings
    
    def reset_chromadb(self):
        """Reset ChromaDB collections (delete all data)."""
        if self.use_chromadb:
            logger.warning("Resetting ChromaDB collections...")
            self.chroma_client.delete_collection("user_preferences")
            self.chroma_client.delete_collection("property_characteristics")
            self._init_chromadb()
            logger.info("ChromaDB reset complete")
