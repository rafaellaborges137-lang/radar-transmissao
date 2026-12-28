"""Etapa 1: le a tabela-resumo (Tabela 4) e os totais gerais de cada RAD em PDF."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import pdfplumber
from config import BRUTO, PRIVADO, RADS

CODIGO = re.compile(r"^T\d{4}\s?-")
DATA = re.compile(r"\d{2}/\d{2}/\d{4}")
SOBRESCRITO = str.maketrans("¹²³⁴⁵⁶⁷⁸⁹⁰", "1234567890")
COLUNAS = ["transmissora", "cod", "descricao", "dt_legal", "dt_transm", "dt_sft", "avanco"]


def limpar(celula):
    return re.sub(r"\s+", " ", celula or "").strip()


def ler_edicao(edicao, arquivo):
    linhas, texto_inicial, comecou = [], [], False
    with pdfplumber.open(arquivo) as pdf:
        for n, pagina in enumerate(pdf.pages[:70], start=1):
            texto = pagina.extract_text() or ""
            texto_inicial.append(texto)
            if "Projetada" not in texto or "Avan" not in texto:
                if comecou:
                    break
                continue
            comecou = True
            lidas = 0
            for tabela in pagina.extract_tables():
                for linha in tabela:
                    celulas = [c for c in map(limpar, linha) if c]
                    if len(celulas) == 7 and CODIGO.match(celulas[1]):
                        linhas.append([edicao, n, *celulas])
                        lidas += 1
            esperadas = sum(bool(DATA.search(l)) and "%" in l for l in texto.splitlines())
            if lidas < esperadas:
                raise ValueError(f"{edicao}, pagina {n}: {lidas} linhas lidas, {esperadas} esperadas")
    corrido = re.sub(r"\s+", " ", " ".join(texto_inicial))
    total = re.search(r"monitora atualmente (\d+)", corrido)
    atraso = re.search(r"há (\d+) empreendimentos em andamento com previsão de atraso", corrido)
    if not total or not atraso:
        raise ValueError(f"{edicao}: totais gerais nao encontrados")
    return linhas, [edicao, int(total[1]), int(atraso[1])]


def main():
    PRIVADO.mkdir(parents=True, exist_ok=True)
    todas, panorama = [], []
    for edicao, nome in RADS.items():
        linhas, totais = ler_edicao(edicao, BRUTO / nome)
        todas += linhas
        panorama.append(totais)
        print(f"{edicao}: {len(linhas)} obras")
    d = pd.DataFrame(todas, columns=["edicao", "pagina", *COLUNAS])
    d["cod"] = d["cod"].str.replace(" ", "")
    for c in ["dt_legal", "dt_transm", "dt_sft"]:
        d[c + "_txt"] = d[c]
        d[c] = pd.to_datetime(d[c].str.extract(f"({DATA.pattern})")[0], format="%d/%m/%Y")
    # "100%16" = 100% com a nota de rodape 16
    partes = d["avanco"].str.translate(SOBRESCRITO).str.extract(r"^(\d{1,3})\s?%\s?(\d*)$")
    d["avanco_pct"] = pd.to_numeric(partes[0])
    com_nota = partes[1].fillna("") != ""
    # nas edicoes antigas, obra pronta aparece como 100% com nota; nas novas, como "Concluido"
    d["concluida"] = d["dt_sft_txt"].str.startswith("Conclu") | ((d["avanco_pct"] == 100) & com_nota)
    if d.duplicated(["edicao", "cod"]).any():
        raise ValueError("codigo repetido na mesma edicao")
    d.to_csv(PRIVADO / "rad_extraido.csv", index=False)
    pd.DataFrame(panorama, columns=["edicao", "obras_monitoradas", "obras_com_atraso"]).to_csv(
        PRIVADO / "panorama.csv", index=False)
    print(f"total: {len(d)} previsoes, {d['cod'].nunique()} obras")


if __name__ == "__main__":
    main()
