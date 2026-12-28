"""Etapa 4: testa as tabelas e grava os valores que o Power BI deve mostrar."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from config import ANONIMIZAR, OURO, PRIVADO

falhas = []


def conferir(nome, ok):
    print(("ok    " if ok else "FALHA ") + nome)
    if not ok:
        falhas.append(nome)


def main():
    t = {f.stem: pd.read_csv(f) for f in OURO.glob("*.csv")}
    p, o, e, i, c = t["fPrevisao"], t["dObra"], t["dEdicao"], t["fInterrupcao"], t["fCurva"]
    for nome, chave in [("dObra", "obra"), ("dEdicao", "edicao"), ("dEstado", "uf"), ("dCalendario", "data")]:
        conferir(f"{nome}[{chave}] sem repeticao", t[nome][chave].is_unique and t[nome][chave].notna().all())
    conferir("fPrevisao: uma linha por obra e edicao", not p.duplicated(["edicao", "obra"]).any())
    conferir("fPrevisao: obras e edicoes cadastradas", p["obra"].isin(o["obra"]).all() and p["edicao"].isin(e["edicao"]).all())
    conferir("fInterrupcao: estados e datas cadastrados", i["uf"].isin(t["dEstado"]["uf"]).all() and i["data"].isin(t["dCalendario"]["data"]).all())
    for q in ["transm", "sft"]:
        conferir(f"no prazo ({q}) so quando avaliavel", (p[f"no_prazo_{q}"] <= p[f"avaliavel_{q}"]).all())
    conferir("curva sempre crescente e dentro da margem", c["chance"].is_monotonic_increasing and c["chance"].between(c["margem_min"], c["margem_max"]).all())
    if ANONIMIZAR:
        nomes = [n for m in ["mapa_obras.csv", "mapa_transmissoras.csv"] for n in pd.read_csv(PRIVADO / m)["original"]]
        texto = "\n".join((OURO / f"{n}.csv").read_text(encoding="utf-8") for n in ["dObra", "fPrevisao"])
        conferir("nenhum codigo ou nome real nas tabelas publicas", not any(n in texto for n in nomes))

    v = []
    for _, r in e.iterrows():
        x = p[p["edicao"] == r["edicao"]]
        for q, rot in [("transm", "Transmissora"), ("sft", "SFT")]:
            n = int(x[f"avaliavel_{q}"].sum())
            v += [["2 Confiabilidade", r["rotulo"], f"Avaliadas {rot}", n],
                  ["2 Confiabilidade", r["rotulo"], f"% No Prazo {rot}", round(x[f"no_prazo_{q}"].sum() / n, 4)]]
        f = t["fPanorama"].set_index("edicao").loc[r["edicao"]]
        v.append(["1 Panorama", r["rotulo"], "% Obras com Atraso", round(f["obras_com_atraso"] / f["obras_monitoradas"], 4)])
    par = p[p["tem_edicao_seguinte"] == 1]
    for faixa, x in par.groupby("faixa_prazo"):
        v += [["3 Radar", faixa, "Comparacoes", len(x)], ["3 Radar", faixa, "% Adiadas", round(x["adiou_transm"].mean(), 4)]]
    u = p[(p["edicao"] == e["edicao"].max()) & (p["aberta"] == 1) & (p["faixa_prazo"] == "Até 6 meses")]
    v.append(["3 Radar", e["rotulo"].iloc[-1], "Obras no Radar", len(u)])
    v += [["4 Interrupcoes", "Tudo", "Ocorrencias", i["cod_perturbacao"].nunique()],
          ["4 Interrupcoes", "Tudo", "Maior Ocorrencia (MW)", round(i.groupby("cod_perturbacao")["mw"].sum().max(), 1)]]
    for ano, x in i.groupby(i["data"].str[:4]):
        if ano >= "2023":
            v += [["4 Interrupcoes", ano, "Carga Cortada (MW)", round(x["mw"].sum(), 1)], ["4 Interrupcoes", ano, "Ocorrencias", x["cod_perturbacao"].nunique()]]
    pd.DataFrame(v, columns=["pagina", "filtro", "medida", "valor"]).to_csv(OURO.parent / "valores_de_conferencia.csv", index=False)
    print(f"{len(v)} valores de conferencia gravados")
    if falhas:
        sys.exit(f"{len(falhas)} teste(s) falharam")


if __name__ == "__main__":
    main()
