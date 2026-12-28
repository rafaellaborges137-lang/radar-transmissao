# Guia de montagem no Power BI Desktop

## 1. Carregar os dados
1. Em **Página Inicial > Transformar dados**, crie o parâmetro `PastaDados` (tipo Texto) com o caminho de `dados\ouro\`, terminando em barra.
2. Para cada bloco de `consultas.pq`, crie uma **Consulta Nula**, dê o nome indicado e cole o código no **Editor Avançado**.
3. Clique em **Fechar e Aplicar**.

## 2. Relações (todas 1 para muitos, filtro em direção única)

| De (1) | Para (muitos) |
|---|---|
| dEdicao[edicao] | fPrevisao[edicao] |
| dEdicao[edicao] | fPanorama[edicao] |
| dObra[obra] | fPrevisao[obra] |
| dEstado[uf] | fInterrupcao[uf] |
| dCalendario[data] | fInterrupcao[data] |

`fPanorama` tem uma linha por edição, então o Power BI pode sugerir 1 para 1. Troque para 1 para muitos.
`fCurva` e `experimento_modelo` ficam soltas de propósito. Apague qualquer outra relação criada automaticamente.

## 3. Ajustes do modelo
- Marque `dCalendario` como **tabela de datas** (coluna `data`) e desligue **Data/hora automática** nas opções.
- **Classificar por coluna:** `dEdicao[rotulo]` por `ordem`; `dCalendario[mes]` por `mes_num`.
- Categoria de dados de `dEstado[estado]`: **Estado ou Província**.
- Crie a tabela `_Medidas` (**Inserir dados**, vazia) e adicione as medidas de `medidas.dax`.
- Aplique `tema.json` em **Exibição > Temas > Procurar temas**.
- Laranja é sempre a transmissora, azul é sempre a SFT e cinza é a data real.

## 4. Páginas

**1 Panorama.** Cartões: `% Obras com Atraso`, `Variação do Atraso (p.p.)`, `Obras Monitoradas`. Linha: `% Obras com Atraso` por `dEdicao[rotulo]`.

**2 Confiabilidade.** Filtro da página: `dEdicao[madura] = 1`. Colunas agrupadas: os dois `% No Prazo` por edição. Linha: `Chance de Estar Pronta` por `fCurva[dias_apos_prometido]`, com as margens como barras de erro. Matriz: `% No Prazo por Grupo` por `dObra[transmissora]`.

**3 Radar.** Cartão: `Obras no Radar`. Barras: `% Adiadas` e `% Antecipadas` por `faixa_prazo`. Tabela com filtros `aberta = 1`, `faixa_prazo = Até 6 meses` e edição mais recente: obra, grupo, data da transmissora, data da SFT, avanço.

**4 Interrupções.** Segmentação: ano e parâmetro `Métrica`. Colunas por ano. Mapa por estado. Tabela das 10 maiores com `Ranking da Ocorrência`. O ano da extração está incompleto: avise no título ao comparar com o anterior.

**5 Método.** Fontes, data de corte, limites e a tabela `experimento_modelo`.

**Detalhe da obra (oculta).** Drill-through por `dObra[obra]`: linhas com as duas datas previstas em cada edição e o prazo legal.

## 5. Conferir
Compare cada página com `dados/valores_de_conferencia.csv`. Se um número não bater, revise relações e filtros antes de seguir.

## 6. Acessibilidade
Escreva texto alternativo em todos os gráficos, defina a ordem de tabulação e nunca use só a cor para diferenciar séries: ative os rótulos.

## 7. Salvar
Use **Arquivo > Salvar como > Projeto do Power BI (.pbip)** dentro da pasta `powerbi`. Ative o recurso nas opções se ele não aparecer.
