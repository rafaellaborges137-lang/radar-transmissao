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
- Cores dos gráficos: laranja (`#D55E00`) para a transmissora e as previsões adiadas, azul (`#1351B4`) para a SFT, verde (`#009E73`) para o prazo legal e as previsões antecipadas, rosa (`#CC79A7`) para as interrupções. O azul é escolhido em cada gráfico, porque o do `tema.json` é outro.

## 4. Páginas

O visual de site já está pronto em `radar-transmissao.pbip`. As páginas têm 1600 de largura, altura variável e exibição **Ajustar à Largura**. O topo, as faixas e o rodapé são imagens de fundo. Menu, "Próxima página" e "Ver detalhe da obra" são botões. No Power BI Desktop, use Ctrl + clique para acioná-los.

**1 Panorama.** Cartões: `% Obras com Atraso`, `Variação do Atraso (p.p.)`, `Obras Monitoradas`. Área (em vez de linha): `% Obras com Atraso` por `dEdicao[rotulo]`. Colunas agrupadas: os dois `% No Prazo` por edição, só com `madura = 1`. Quatro cartões levam às outras páginas.

**2 Confiabilidade.** Filtro da página: `dEdicao[madura] = 1`. Três cartões com `Chance de Estar Pronta` em 0, 90 e 180 dias. Colunas agrupadas: os dois `% No Prazo` por edição. Linha: `Chance de Estar Pronta` por `fCurva[dias_apos_prometido]`, com as margens como barras de erro. As margens da curva aparecem como faixa clara. Matriz: `% No Prazo por Grupo` por `dObra[transmissora]`.

**3 Radar.** Cartão: `Obras no Radar`. Dois cartões com `% Adiadas`, um para cada `faixa_prazo`. Barras: `% Adiadas` e `% Antecipadas` por `faixa_prazo`. Tabela com filtros `aberta = 1`, `faixa_prazo = Até 6 meses` e edição mais recente: obra, grupo, data da transmissora, data da SFT, avanço. O botão "Ver detalhe da obra" acende quando uma obra é escolhida na tabela.

**4 Interrupções.** Segmentação: ano e parâmetro `Métrica`. Colunas por ano. Mapa por estado. Tabela das 10 maiores com `Ranking da Ocorrência`. O ano da extração está incompleto: avise no título ao comparar com o anterior.

**5 Método.** Fontes, data de corte, limites e a tabela `experimento_modelo`.

**Detalhe da obra (oculta).** Drill-through por `dObra[obra]`: linhas com as duas datas previstas em cada edição e o prazo legal. Três cartões com as datas. O eixo vertical do gráfico começa em `Início do Eixo de Datas` e termina em `Fim do Eixo de Datas`.

## 5. Conferir
Compare cada página com `dados/valores_de_conferencia.csv`. Se um número não bater, revise relações e filtros antes de seguir.

## 6. Acessibilidade
Escreva texto alternativo em todos os gráficos, defina a ordem de tabulação e nunca use só a cor para diferenciar séries: ative os rótulos.

## 7. Salvar
Use **Arquivo > Salvar como > Projeto do Power BI (.pbip)** dentro da pasta `powerbi`. Ative o recurso nas opções se ele não aparecer.
