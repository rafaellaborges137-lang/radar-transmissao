"""Configuracoes do projeto. Para incluir uma nova edicao do RAD, acrescente uma linha em RADS."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "dados" / "bruto"
PRIVADO = RAIZ / "dados" / "privado"   # nomes reais; fica fora do GitHub
OURO = RAIZ / "dados" / "ouro"         # tabelas lidas pelo Power BI

RADS = {
    "2025-03": "202503_RAD_Trimestral.pdf",
    "2025-06": "202506_RAD_Trimestral.pdf",
    "2025-09": "202509_RAD_Trimestral.pdf",
    "2025-12": "202512_RAD_Trimestral.pdf",
    "2026-03": "RAD_Marco_2026_2.pdf",
    "2026-06": "RAD_Junho_2026.pdf",
    "2026-09": "RAD_Setembro_2026_1.pdf",
}
SIGET = "siget-contrato-empreendimento-obra-modulo.csv"
ONS = "INTERRUPCAO_CARGA.xlsx"

# True: transmissoras viram "Grupo 01" e obras viram "Obra 001" nas tabelas publicas.
ANONIMIZAR = True

DIAS_PERTO = 180        # "perto do prazo" = ate 6 meses
REAMOSTRAGENS = 1000    # usadas na margem da curva

# mesma empresa com grafias diferentes entre edicoes do RAD
NOMES_IGUAIS = {"FURNAS": "FURNAS (AXIA)", "ELETRONORTE": "ELETRONORTE (AXIA NORTE)"}
