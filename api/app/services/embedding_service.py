import json
import time
import numpy as np
from google import genai
from google.genai import errors as genai_errors

from app.core.config import Settings
from app.core.database import Database
from app.models.product import ProductoORM, SearchResult

class EmbeddingService:
    def __init__(self, settings: Settings, db: Database):
        self.db = db
        self.model = settings.EMBEDDING_MODEL
        self.client = genai.Client(api_key=settings.GOOGLE_API_KEY)
        self.embeddings = {}
        self.products = {}
        self.ready = False

    def _embed_with_backoff(self, descriptions: list[str], max_retries: int = 6):
        delay = 15
        for attempt in range(max_retries):
            try:
                return self.client.models.embed_content(
                    model=self.model,
                    contents=descriptions
                )
            except genai_errors.ClientError as e:
                if "429" in str(e) and attempt < max_retries - 1:
                    print(f"Rate limit alcanzado. Esperando {delay}s antes de reintentar (intento {attempt + 1}/{max_retries})...")
                    time.sleep(delay)
                    delay = min(delay * 2, 120)
                else:
                    raise

    def load_embeddings(self):
        session = self.db.get_session()
        try:
            all_products = session.query(ProductoORM).all()

            without_embedding = [p for p in all_products if p.embedding is None]
            with_embedding    = [p for p in all_products if p.embedding is not None]

            for product in with_embedding:
                self.embeddings[product.plu] = np.array(json.loads(product.embedding))
                self.products[product.plu] = {
                    "plu": product.plu,
                    "descripcion": product.descripcion,
                    "nompro": product.nompro
                }

            print(f"{len(with_embedding)} embeddings cargados desde BD.")
            print(f"{len(without_embedding)} productos sin embedding, generando...")

            batch_size = 5
            for i in range(0, len(without_embedding), batch_size):
                
                batch = without_embedding[i:i + batch_size]
                descriptions = [p.descripcion for p in batch]

                result = self._embed_with_backoff(descriptions)

                for product, embedding in zip(batch, result.embeddings):
                    vec = list(embedding.values)
                    product.embedding = json.dumps(vec)
                    self.embeddings[product.plu] = np.array(vec)
                    self.products[product.plu] = {
                        "plu": product.plu,
                        "descripcion": product.descripcion,
                        "nompro": product.nompro
                    }

                session.commit()
                print(f"Lote {i // batch_size + 1} guardado ({len(self.embeddings)}/{len(all_products)})")
                time.sleep(6)

            self.ready = True
            print("Embeddings listos.")

        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        result = self.client.models.embed_content(
            model=self.model,
            contents=query
        )
        query_vec = np.array(result.embeddings[0].values)

        scores = []
        for plu, vec in self.embeddings.items():
            similarity = self._cosine_similarity(query_vec, vec)
            scores.append((plu, similarity))

        scores.sort(key=lambda x: x[1], reverse=True)

        results = []
        for plu, score in scores[:top_k]:
            product = self.products[plu]
            results.append(SearchResult(
                plu=product["plu"],
                descripcion=product["descripcion"],
                nompro=product["nompro"],
                score=round(score, 4)
            ))
        return results

    def _cosine_similarity(self, vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        dot_product = np.dot(vec_a, vec_b)
        magnitude   = np.linalg.norm(vec_a) * np.linalg.norm(vec_b)
        return float(dot_product / magnitude)