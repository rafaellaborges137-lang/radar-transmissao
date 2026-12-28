# Radar da Transmissão

Quando uma obra de transmissão de energia promete ficar pronta em uma data, ela cumpre? Este projeto compara as previsões publicadas pela ANEEL com as datas reais de conclusão e mostra o resultado em um painel do Power BI.

> Estudo pessoal, feito só com dados públicos. Não representa a posição da ANEEL, do ONS ou das transmissoras.

## Principais resultados

Edições de março de 2025 a março de 2026, com data de corte em 27/12/2026:

- As transmissoras cumpriram de **5% a 25%** das datas previstas, conforme a edição. As datas projetadas pela fiscalização (SFT) foram cumpridas em **33% a 55%** dos casos.
- Perto do prazo (até 6 meses), **65%** das previsões foram adiadas na edição seguinte. Longe dele, **4%**.
- Entre as obras previstas para até 6 meses, a chance estimada de estar pronta é de **12%** na data prometida, **45%** após 90 dias e **70%** após 180 dias.
- O percentual de obras com previsão de atraso subiu de **16,69%** (mar/2025) para **26,45%** (set/2026).

## O painel

O painel tem cinco páginas com menu, como um site, e uma página de detalhe para cada obra.

![Página Panorama: 26,45% das obras com previsão de atraso em set/2026 e a evolução por edição](imagens/1-panorama.png)

<details>
<summary>Ver as outras páginas</summary>

**Confiabilidade:** quantas previsões foram cumpridas e a chance de a obra ficar pronta depois da data prometida.

![Página Confiabilidade: previsões cumpridas por edição, curva de chance e percentual por grupo](imagens/2-confiabilidade.png)

**Radar:** obras previstas para os próximos 6 meses e com que frequência as datas mudam.

![Página Radar: previsões adiadas e antecipadas e a tabela com 52 obras](imagens/3-radar.png)

**Interrupções:** cortes de carga registrados pelo ONS, por ano e por estado.

![Página Interrupções: carga cortada por ano, mapa por estado e as 10 maiores ocorrências](imagens/4-interrupcoes.png)

**Método:** fontes, data de corte, limites e o experimento com modelo, de ganho inconclusivo.

![Página Método: fontes, data de corte, limites e tabela do experimento](imagens/5-metodo.png)

</details>

## Como funciona

1. `1_extrair_rad.py` lê a tabela-resumo de sete relatórios em PDF (838 previsões, 156 obras).
2. `2_montar_tabelas.py` cruza com o SIGET e o ONS e monta um modelo estrela.
3. `3_experimento_modelo.py` testa se um modelo de aprendizado de máquina supera regras simples.
4. `4_validar.py` testa as tabelas e gera os valores esperados no painel.

**Ferramentas:** Python, Pandas, pdfplumber, scikit-learn, Power BI, DAX e Power Query.

## Por que o painel não usa o modelo

O Random Forest errou em média 121 dias, contra 132 de supor que nada muda, mas o ganho cabe na margem de erro (de -11 a 37 dias). Para ordenar os adiamentos, ficou pouco acima de olhar só a proximidade do prazo (AUC de 0,93 contra 0,90). A regra simples é mais fácil de explicar e quase tão boa.

## Limites

- As obras são as prioritárias do acompanhamento diferenciado, não uma amostra de todas.
- A mesma obra aparece em várias edições, então os percentuais por edição não são independentes.
- As previsões da SFT costumam ser mais tardias, o que ajuda a cumpri-las.
- Quando as fontes divergem sobre a conclusão, vale a data mais cedo. Obras sem confirmação de término contam como não prontas.
- A curva descreve o histórico. As obras de 2026 foram mais lentas que as de 2025.
- Obras e transmissoras têm apelidos para evitar um ranking público, mas os dados originais são abertos e permitem reconstituir os nomes.
- A SFT já usa regressão e outras técnicas para estimar conclusões, como descrito no próprio relatório.

## Como executar

Coloque os originais em `dados/bruto` (veja o `LEIA-ME.md` da pasta) e rode:

```
pip install -r requirements.txt
python src/1_extrair_rad.py
python src/2_montar_tabelas.py
python src/3_experimento_modelo.py
python src/4_validar.py
```

A montagem do painel está em `powerbi/GUIA_DE_MONTAGEM.md`.

Para abrir o painel pronto, use `powerbi/radar-transmissao.pbip` no Power BI Desktop. Em **Transformar dados > Editar parâmetros**, troque `PastaDados` pelo caminho da sua pasta `dados/ouro`, com barra no final, e clique em **Atualizar**.

## Fontes

- ANEEL, Relatório de Acompanhamento Diferenciado da Expansão da Transmissão, sete edições (mar/2025 a set/2026)
- ANEEL, Dados Abertos, SIGET (licença ODbL)
- ONS, Dados Abertos, Interrupção de Carga (licença CC-BY)

## Autora

Rafaella Borges Ribeiro, Engenharia de Software. [LinkedIn](https://linkedin.com/in/rafaella-borges-031603211)
