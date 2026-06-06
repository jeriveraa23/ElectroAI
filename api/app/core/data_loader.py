import pandas as pd
from app.core.config import Settings
from app.core.database import Database
from app.models.product import ProductoORM
from app.models.client import PedidoORM

class DataLoader:
    """Carga datos desde Excel a PostgreSQL si las tablas están vacías"""

    
    def __init__(self, db: Database, settings: Settings):
        self.db = db
        self.data_path = settings.DATA_PATH

    def load_if_empty(self):
        session = self.db.get_session()
        try:
            count = session.query(ProductoORM).count()
        finally:
            session.close()
        
        if count > 0:
            print("La BD ya tiene datos.")
            return
        
        print("Tablas vacías, cargando datos desde excel...")
        self._load_products()
        self._load_orders()
        print("Datos cargados correctamente.")
    
    def _load_products(self):
        df_products = pd.read_excel(f"{self.data_path}/productos.xlsx")
        df_products.columns = [col.strip().lower() for col in df_products.columns]
        df_products = df_products.fillna("")
        df_products["plu"] = df_products["plu"].astype(str).str.strip()

        df_orders = pd.read_excel(f"{self.data_path}/pedidos.xlsx")
        df_orders.columns = [col.strip().lower() for col in df_orders.columns]
      
        plu_in_orders = df_orders["refer"].astype(str).str.strip().unique()
        df = df_products[df_products["plu"].isin(plu_in_orders)]
        df = df.head(500)     
        records = df.to_dict("records")

        session = self.db.get_session()
        try:
            for row in records:
                session.add(ProductoORM(**row))
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def _load_orders(self):
        df = pd.read_excel(f"{self.data_path}/pedidos.xlsx")
        df.columns = [col.strip().lower() for col in df.columns]
        df = df.fillna("")
        df["refer"] = df["refer"].astype(str).str.strip()

        session = self.db.get_session()
        try:
            for row in df.to_dict("records"):
                session.add(PedidoORM(**row))
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
