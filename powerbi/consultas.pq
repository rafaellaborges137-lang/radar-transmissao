// Power Query: crie primeiro o parametro PastaDados (Texto) com o caminho da pasta dados\ouro,
// terminando em barra. Exemplo: C:\projetos\radar-transmissao\dados\ouro\
// Depois, crie uma Consulta Nula para cada bloco abaixo, com o nome indicado, e cole no Editor Avancado.
// "en-US" garante que 73.5 seja lido como 73,5 mesmo com o Windows em portugues.

// ===== fPrevisao =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "fPrevisao.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"edicao", type text},
        {"obra", type text},
        {"dt_transm", type date},
        {"dt_sft", type date},
        {"avanco_pct", Int64.Type},
        {"aberta", Int64.Type},
        {"dias_ate_prazo", Int64.Type},
        {"faixa_prazo", type text},
        {"avaliavel_transm", Int64.Type},
        {"no_prazo_transm", Int64.Type},
        {"erro_dias_transm", Int64.Type},
        {"avaliavel_sft", Int64.Type},
        {"no_prazo_sft", Int64.Type},
        {"erro_dias_sft", Int64.Type},
        {"tem_edicao_seguinte", Int64.Type},
        {"adiou_transm", Int64.Type},
        {"antecipou_transm", Int64.Type},
        {"mudou_dias_transm", Int64.Type},
        {"adiou_sft", Int64.Type},
        {"antecipou_sft", Int64.Type},
        {"mudou_dias_sft", Int64.Type}
    }, "en-US")
in
    Tipos

// ===== fInterrupcao =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "fInterrupcao.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"cod_perturbacao", type text},
        {"data", type date},
        {"hora", Int64.Type},
        {"uf", type text},
        {"agente", type text},
        {"mw", type number},
        {"minutos", type number},
        {"mwh", type number},
        {"rede_basica", type text}
    }, "en-US")
in
    Tipos

// ===== fPanorama =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "fPanorama.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"edicao", type text},
        {"obras_monitoradas", Int64.Type},
        {"obras_com_atraso", Int64.Type}
    }, "en-US")
in
    Tipos

// ===== fCurva =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "fCurva.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"dias_apos_prometido", Int64.Type},
        {"chance", type number},
        {"margem_min", type number},
        {"margem_max", type number}
    }, "en-US")
in
    Tipos

// ===== dObra =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "dObra.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"obra", type text},
        {"transmissora", type text},
        {"tipo", type text},
        {"dt_legal", type date},
        {"dt_real", type date},
        {"situacao", type text}
    }, "en-US")
in
    Tipos

// ===== dEdicao =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "dEdicao.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"edicao", type text},
        {"ordem", Int64.Type},
        {"dt_edicao", type date},
        {"rotulo", type text},
        {"madura", Int64.Type}
    }, "en-US")
in
    Tipos

// ===== dEstado =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "dEstado.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"uf", type text},
        {"estado", type text},
        {"regiao", type text}
    }, "en-US")
in
    Tipos

// ===== dCalendario =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "dCalendario.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"data", type date},
        {"ano", Int64.Type},
        {"mes_num", Int64.Type},
        {"mes", type text},
        {"ano_mes", type text},
        {"trimestre", type text}
    }, "en-US")
in
    Tipos

// ===== experimento_modelo =====
let
    Arquivo = Csv.Document(File.Contents(PastaDados & "experimento_modelo.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Arquivo, [PromoteAllScalars = true]),
    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipos = Table.TransformColumnTypes(Vazios, {
        {"pergunta", type text},
        {"n_treino", Int64.Type},
        {"n_teste", Int64.Type},
        {"regra_simples", type number},
        {"modelo", type number},
        {"ganho_min", type number},
        {"ganho_max", type number}
    }, "en-US")
in
    Tipos

