-- Tabla productos

CREATE TABLE IF NOT EXISTS productos (
    plu         VARCHAR(50)  PRIMARY KEY,
    descripcion VARCHAR(255) NOT NULL,
    codigo      INTEGER,
    coduni1     VARCHAR(20),
    nomuni1     VARCHAR(50), 
    codpro      INTEGER,
    nompro      VARCHAR(100),
    coduni2     VARCHAR(20), 
    tipo_inv    VARCHAR(50),
    embedding   TEXT
);

-- Tabla pedidos

CREATE TABLE IF NOT EXISTS pedidos (
    id         SERIAL        PRIMARY KEY,
    codemp     INTEGER,                   
    codvend    INTEGER,              
    tipoped    VARCHAR(20),               
    numped     INTEGER,                   
    nitcli     VARCHAR(50)   NOT NULL,    
    succli     INTEGER,                    
    fecped     VARCHAR(20),               
    codpro     INTEGER,                    
    refer      VARCHAR(50)   NOT NULL,    
    descrip    VARCHAR(255),             
    cantped    INTEGER,                   
    vlrbruped  NUMERIC(15,2),            
    ivabruped  NUMERIC(15,2),              
    vlrnetoped NUMERIC(15,2),            
    estado     VARCHAR(50),              
    tipo       VARCHAR(50),             
    obsped     TEXT      
);

-- Índices

CREATE INDEX IF NOT EXISTS idx_pedidos_nitcli ON pedidos(nitcli);
CREATE INDEX IF NOT EXISTS idx_pedidos_refer  ON pedidos(refer);