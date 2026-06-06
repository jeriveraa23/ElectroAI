from app.core.database import Database
from app.models.client import PedidoORM, ProductSuggestion, SuggestedSale
from app.models.product import ProductoORM


class RecommendationService:

    def __init__(self, db: Database):
        self._db = db

    def get_all_nits(self) -> list[str]:
        session = self._db.get_session()
        try:
            rows = session.query(PedidoORM.nitcli).distinct().order_by(PedidoORM.nitcli).all()
            return [row.nitcli for row in rows]
        finally:
            session.close()

    def nit_exists(self, nit: str) -> bool:
        session = self._db.get_session()
        try:
            row = session.query(PedidoORM.nitcli).filter(PedidoORM.nitcli == nit).first()
            return row is not None
        finally:
            session.close()

    def get_suggested_sale(self, nit: str, top_k: int = 10) -> SuggestedSale:
        session = self._db.get_session()
        try:
            # Paso 1: productos que ya compró el cliente
            my_rows = session.query(PedidoORM.refer).filter(PedidoORM.nitcli == nit).distinct().all()
            my_products = {row.refer for row in my_rows}

            if not my_products:
                return SuggestedSale(nit=nit, similar_clients=0, suggestions=[])

            # Paso 2: clientes que compraron al menos uno de esos productos
            similar_rows = (
                session.query(PedidoORM.nitcli)
                .filter(PedidoORM.refer.in_(my_products))
                .filter(PedidoORM.nitcli != nit)
                .distinct()
                .all()
            )
            similar_nits = [row.nitcli for row in similar_rows]

            if not similar_nits:
                return SuggestedSale(nit=nit, similar_clients=0, suggestions=[])

            # Paso 3: contar cuántos clientes similares compraron cada producto nuevo
            suggestion_counts = {}
            for similar_nit in similar_nits:
                their_rows = session.query(PedidoORM.refer).filter(PedidoORM.nitcli == similar_nit).distinct().all()
                their_products = set([row.refer for row in their_rows])

                new_products = their_products - my_products

                for plu in new_products:
                    if plu not in suggestion_counts:
                        suggestion_counts[plu] = 0
                    suggestion_counts[plu] += 1

            # Paso 4: ordenar por frecuencia y tomar los top_k
            sorted_suggestions = sorted(suggestion_counts.items(), key=lambda x: x[1], reverse=True)
            top_suggestions = sorted_suggestions[:top_k]

            # Paso 5: buscar el detalle de cada producto sugerido
            suggestions = []
            for plu, count in top_suggestions:
                product = session.query(ProductoORM).filter(ProductoORM.plu == plu).first()
                if product:
                    suggestions.append(ProductSuggestion(
                        plu=product.plu,
                        descripcion=product.descripcion,
                        nompro=product.nompro,
                        client_count=count
                    ))

            return SuggestedSale(nit=nit, similar_clients=len(similar_nits), suggestions=suggestions)

        finally:
            session.close()