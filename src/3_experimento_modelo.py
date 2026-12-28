"""Etapa 3 (experimento): um modelo preve melhor que regras simples?
Treina nas mudancas ate a 5a edicao e testa nas seguintes. Resultado: ganho inconclusivo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import roc_auc_score
from config import OURO, PRIVADO

CORTE_TREINO = 5     # a mudanca precisa ter terminado ate esta edicao para entrar no treino
VARIAVEIS = ["avanco_pct", "dias_ate_prazo", "diferenca_sft", "folga_legal", "mudanca_anterior"]


def main():
    d = pd.read_csv(PRIVADO / "base_completa.csv", parse_dates=["dt_legal", "dt_transm", "dt_sft"])
    d = d[d["tem_edicao_seguinte"]].sort_values(["cod", "ordem"])
    d["diferenca_sft"] = (d["dt_sft"] - d["dt_transm"]).dt.days
    d["folga_legal"] = (d["dt_legal"] - d["dt_transm"]).dt.days
    d["avanco_pct"] = d["avanco_pct"].fillna(0)
    g = d.groupby("cod")
    seguida = g["ordem"].shift(1) == d["ordem"] - 1
    d["mudanca_anterior"] = g["mudou_dias_transm"].shift(1).where(seguida).fillna(0)

    treino, teste = d[d["ordem"] + 1 <= CORTE_TREINO], d[d["ordem"] + 1 > CORTE_TREINO]
    y_dias, y_adiou = teste["mudou_dias_transm"].to_numpy(), teste["adiou_transm"].to_numpy(bool)
    p_dias, p_adiou = [], []
    for s in range(5):
        op = dict(n_estimators=400, min_samples_leaf=8, random_state=s, n_jobs=-1)
        p_dias.append(RandomForestRegressor(**op).fit(treino[VARIAVEIS], treino["mudou_dias_transm"]).predict(teste[VARIAVEIS]))
        p_adiou.append(RandomForestClassifier(**op).fit(treino[VARIAVEIS], treino["adiou_transm"]).predict_proba(teste[VARIAVEIS])[:, 1])
    p_dias, p_adiou = np.mean(p_dias, 0), np.mean(p_adiou, 0)
    regra = -teste["dias_ate_prazo"].to_numpy()

    contrato = teste["cod"].str[:9].to_numpy()
    nomes, r, ganho_dias, ganho_auc = np.unique(contrato), np.random.RandomState(0), [], []
    posicoes = {c: np.flatnonzero(contrato == c) for c in nomes}
    for _ in range(1000):
        i = np.concatenate([posicoes[c] for c in r.choice(nomes, len(nomes))])
        ganho_dias.append(np.abs(y_dias[i]).mean() - np.abs(y_dias[i] - p_dias[i]).mean())
        if 0 < y_adiou[i].sum() < len(i):
            ganho_auc.append(roc_auc_score(y_adiou[i], p_adiou[i]) - roc_auc_score(y_adiou[i], regra[i]))
    linha = lambda pergunta, simples, modelo, ganho: [pergunta, len(treino), len(teste), round(simples, 3), round(modelo, 3),
                                                    *np.percentile(ganho, [2.5, 97.5]).round(3)]
    t = pd.DataFrame([
        linha("Erro médio em dias (menor é melhor)", np.abs(y_dias).mean(), np.abs(y_dias - p_dias).mean(), ganho_dias),
        linha("Acerto em ordenar adiamentos, AUC (maior é melhor)", roc_auc_score(y_adiou, regra), roc_auc_score(y_adiou, p_adiou), ganho_auc),
    ], columns=["pergunta", "n_treino", "n_teste", "regra_simples", "modelo", "ganho_min", "ganho_max"])
    t.to_csv(OURO / "experimento_modelo.csv", index=False)
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
