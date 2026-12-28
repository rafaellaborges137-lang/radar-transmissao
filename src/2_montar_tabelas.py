"""Etapa 2: cruza RAD, SIGET e ONS e grava o modelo estrela em dados/ouro."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from config import (ANONIMIZAR, BRUTO, DIAS_PERTO, NOMES_IGUAIS, ONS, OURO, PRIVADO,
                    REAMOSTRAGENS, SIGET)

MESES = "Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro".split()
ESTADOS = {
    "Norte": "AC:Acre AM:Amazonas AP:Amapá PA:Pará RO:Rondônia RR:Roraima TO:Tocantins",
    "Nordeste": "AL:Alagoas BA:Bahia CE:Ceará MA:Maranhão PB:Paraíba PE:Pernambuco PI:Piauí RN:Rio_Grande_do_Norte SE:Sergipe",
    "Centro-Oeste": "DF:Distrito_Federal GO:Goiás MS:Mato_Grosso_do_Sul MT:Mato_Grosso",
    "Sudeste": "ES:Espírito_Santo MG:Minas_Gerais RJ:Rio_de_Janeiro SP:São_Paulo",
    "Sul": "PR:Paraná RS:Rio_Grande_do_Sul SC:Santa_Catarina",
}


def gravar(df, nome):
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[c]):
            df[c] = df[c].dt.strftime("%Y-%m-%d")
        elif pd.api.types.is_bool_dtype(df[c]):
            df[c] = df[c].astype(int)
    df.to_csv(OURO / f"{nome}.csv", index=False, encoding="utf-8")
    print(f"{nome}: {len(df)} linhas")


def ler_siget():
    s = pd.read_csv(BRUTO / SIGET, sep=";", dtype=str, keep_default_na=False)
    corte = pd.to_datetime(s["DatGeracaoConjuntoDados"]).max()
    for c in ["DatOprComObr", "DatEfeOprComEpd"]:
        s[c] = pd.to_datetime(s[c], format="%d/%m/%Y", errors="coerce")
    g = s.groupby("IdeOnsEpd").agg(ultima=("DatOprComObr", "max"),
                                   pendentes=("DatOprComObr", lambda x: x.isna().sum()),
                                   efetiva=("DatEfeOprComEpd", "max"))
    g.loc[g["pendentes"] > 0, "ultima"] = pd.NaT   # so vale se todas as partes terminaram
    return g, corte


def avaliar(d, corte):
    """Data real = a mais favoravel entre SIGET e RAD. Previsao avaliavel = feita com a obra
    aberta e com data entre o fim da edicao e a data de corte."""
    aberta = ~d["concluida"] & ~(d["dt_real"] <= d["dt_edicao"])
    d["aberta"] = aberta
    for q in ["transm", "sft"]:
        dt = d[f"dt_{q}"]
        ok = aberta & (dt > d["dt_edicao"]) & (dt <= corte)
        d[f"avaliavel_{q}"] = ok
        d[f"no_prazo_{q}"] = ok & (d["dt_real"] <= dt)
        d[f"erro_dias_{q}"] = (d["dt_real"] - dt).dt.days.where(ok)
    return d


def movimentos(d):
    """Compara cada obra aberta com a edicao imediatamente seguinte."""
    d = d.sort_values(["cod", "ordem"]).reset_index(drop=True)
    p = d.groupby("cod")[["ordem", "dt_transm", "dt_sft", "concluida"]].shift(-1)
    par = ((p["ordem"] == d["ordem"] + 1) & ~d["concluida"] & p["concluida"].eq(False)
           & d["dt_sft"].notna() & p["dt_sft"].notna())
    d["tem_edicao_seguinte"] = par
    for q in ["transm", "sft"]:
        dias = (p[f"dt_{q}"] - d[f"dt_{q}"]).dt.days.where(par)
        d[f"mudou_dias_{q}"] = dias
        d[f"adiou_{q}"] = dias > 0
        d[f"antecipou_{q}"] = dias < 0
    d["dias_ate_prazo"] = (d["dt_transm"] - d["dt_edicao"]).dt.days
    d["faixa_prazo"] = np.where(d["dias_ate_prazo"] <= DIAS_PERTO, "Até 6 meses", "Mais de 6 meses")
    return d


def curva_km(x, corte):
    """Kaplan-Meier: chance de a obra estar pronta ate X dias apos a data prometida."""
    fim = x["dt_real"].where(x["dt_real"] <= corte)
    limite = pd.Series(corte, index=x.index).where(x["no_siget"], x["ultima_aberta"])
    t = (fim.fillna(limite) - x["dt_transm"]).dt.days.to_numpy()
    ev = fim.notna().to_numpy()
    s, pontos = 1.0, []
    for k in np.unique(t[ev]):
        s *= 1 - ((t == k) & ev).sum() / (t >= k).sum()
        pontos.append((k, 1 - s))
    return pontos


def montar_curva(d, corte):
    x = d[d["aberta"] & (d["dt_transm"] > d["dt_edicao"]) & (d["dias_ate_prazo"] <= DIAS_PERTO)]
    x = x.sort_values("ordem").drop_duplicates("cod").reset_index(drop=True)
    grade = np.arange(0, 271, 10)

    def ler(pontos):
        return np.array([max([v for k, v in pontos if k <= g], default=0.0) for g in grade])

    r = np.random.RandomState(0)
    contrato = x["cod"].str[:9]
    grupos = [x[contrato == c] for c in contrato.unique()]
    sim = [ler(curva_km(pd.concat([grupos[i] for i in r.randint(len(grupos), size=len(grupos))],
                                  ignore_index=True), corte)) for _ in range(REAMOSTRAGENS)]
    baixo, alto = np.percentile(sim, [2.5, 97.5], axis=0)
    print(f"curva: {len(x)} obras, {contrato.nunique()} contratos")
    return pd.DataFrame({"dias_apos_prometido": grade, "chance": ler(curva_km(x, corte)).round(4),
                         "margem_min": baixo.round(4), "margem_max": alto.round(4)})


def apelidos(valores, prefixo, digitos, arquivo):
    """Apelido sorteado uma vez e guardado em dados/privado, para nao mudar entre execucoes."""
    caminho = PRIVADO / arquivo
    mapa = dict(pd.read_csv(caminho).values) if caminho.exists() else {}
    novos = [v for v in sorted(set(valores)) if v not in mapa]
    np.random.default_rng().shuffle(novos)
    for v in novos:
        mapa[v] = f"{prefixo} {len(mapa) + 1:0{digitos}d}"
    pd.DataFrame(mapa.items(), columns=["original", "apelido"]).to_csv(caminho, index=False)
    return mapa


def main():
    OURO.mkdir(parents=True, exist_ok=True)
    datas = ["dt_legal", "dt_transm", "dt_sft"]
    d = pd.read_csv(PRIVADO / "rad_extraido.csv", parse_dates=datas)
    d["transmissora"] = d["transmissora"].replace(NOMES_IGUAIS)
    d["dt_edicao"] = pd.to_datetime(d["edicao"]) + pd.offsets.MonthEnd(0)
    d["ordem"] = d["edicao"].rank(method="dense").astype(int)

    siget, corte = ler_siget()
    d = d.join(siget, on="cod")
    d["no_siget"] = d["pendentes"].notna()
    d = d.join(d[d["concluida"]].groupby("cod")["dt_transm"].min().rename("pronta_rad"), on="cod")
    d["dt_real"] = d[["ultima", "efetiva", "pronta_rad"]].min(axis=1)
    d = d.join(d[~d["concluida"]].groupby("cod")["dt_edicao"].max().rename("ultima_aberta"), on="cod")
    d = movimentos(avaliar(d, corte))
    d.to_csv(PRIVADO / "base_completa.csv", index=False)

    ult = d.sort_values("ordem").groupby("cod", as_index=False).last()
    if ANONIMIZAR:
        obra = apelidos(ult["cod"], "Obra", 3, "mapa_obras.csv")
        grupo = apelidos(ult["transmissora"], "Grupo", 2, "mapa_transmissoras.csv")
    else:
        obra = dict(zip(ult["cod"], ult["cod"]))
        grupo = {v: v for v in ult["transmissora"]}

    dobra = pd.DataFrame({"obra": ult["cod"].map(obra), "transmissora": ult["transmissora"].map(grupo),
                          "tipo": np.where(ult["descricao"].str.contains(r"\bLTs?\b"), "Linha", "Subestação e outros"),
                          "dt_legal": ult["dt_legal"], "dt_real": ult["dt_real"],
                          "situacao": np.where(ult["dt_real"].notna(), "Pronta", "Em aberto")})
    if not ANONIMIZAR:
        dobra.insert(1, "descricao", ult["descricao"])
    gravar(dobra.sort_values("obra"), "dObra")

    d["obra"] = d["cod"].map(obra)
    inteiros = [c for c in d.columns if c.startswith(("erro_dias", "mudou_dias"))] + ["avanco_pct", "dias_ate_prazo"]
    d[inteiros] = d[inteiros].astype("Int64")
    gravar(d.sort_values(["ordem", "obra"])[
        ["edicao", "obra", "dt_transm", "dt_sft", "avanco_pct", "aberta", "dias_ate_prazo", "faixa_prazo",
         "avaliavel_transm", "no_prazo_transm", "erro_dias_transm", "avaliavel_sft", "no_prazo_sft", "erro_dias_sft",
         "tem_edicao_seguinte", "adiou_transm", "antecipou_transm", "mudou_dias_transm",
         "adiou_sft", "antecipou_sft", "mudou_dias_sft"]], "fPrevisao")

    ed = d.drop_duplicates("edicao").sort_values("ordem")
    gravar(pd.DataFrame({"edicao": ed["edicao"], "ordem": ed["ordem"], "dt_edicao": ed["dt_edicao"],
                         "rotulo": ed["dt_edicao"].dt.month.map(lambda m: MESES[m - 1][:3]) + "/" + ed["edicao"].str[:4],
                         "madura": (corte - ed["dt_edicao"]).dt.days > DIAS_PERTO}), "dEdicao")
    gravar(pd.read_csv(PRIVADO / "panorama.csv"), "fPanorama")
    gravar(montar_curva(d, corte), "fCurva")

    o = pd.read_excel(BRUTO / ONS)
    quando = pd.to_datetime(o["din_interrupcaocarga"])
    gravar(pd.DataFrame({"cod_perturbacao": o["cod_perturbacao"], "data": quando.dt.normalize(),
                         "hora": quando.dt.hour, "uf": o["id_estado"], "agente": o["nom_agente"],
                         "mw": o["val_cargainterrompida_mw"].round(3), "minutos": o["val_tempomedio_minutos"],
                         "mwh": o["val_energianaosuprida_mwh"].round(3),
                         "rede_basica": o["flg_envolveuredebasica"].map({"S": "Sim", "N": "Não"})}), "fInterrupcao")
    gravar(pd.DataFrame([[p.split(":")[0], p.split(":")[1].replace("_", " "), r]
                         for r, l in ESTADOS.items() for p in l.split()],
                        columns=["uf", "estado", "regiao"]), "dEstado")

    c = pd.DataFrame({"data": pd.date_range("2007-01-01", f"{corte.year}-12-31")})
    c["ano"], c["mes_num"] = c["data"].dt.year, c["data"].dt.month
    c["mes"] = c["mes_num"].map(lambda m: MESES[m - 1])
    c["ano_mes"] = c["data"].dt.strftime("%Y-%m")
    c["trimestre"] = "T" + c["data"].dt.quarter.astype(str)
    gravar(c, "dCalendario")
    gravar(pd.DataFrame({"chave": ["data_corte"], "valor": [corte.strftime("%Y-%m-%d")]}), "parametros")


if __name__ == "__main__":
    main()
