from __future__ import annotations

from io import BytesIO
from pathlib import Path
import sys
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd


ARQUIVO_RELATORIO = Path("relatorio.xlsx")
COLUNAS_OBRIGATORIAS = {"data", "descricao", "valor"}
MAPA_CATEGORIAS = {
    "Transporte": ["uber", "99", "taxi", "combustivel", "posto", "ipiranga"],
    "Alimentacao": ["ifood", "restaurante", "lanchonete", "padaria", "cafe"],
    "Mercado": ["mercado", "supermercado", "atacadao", "hortifruti"],
    "Moradia": ["aluguel", "condominio", "imobiliaria"],
    "Contas": ["energia", "light", "agua", "saneamento", "gas", "internet", "net", "vivo"],
    "Educacao": ["curso", "udemy", "livraria", "escola", "faculdade"],
    "Saude": ["farmacia", "hospital", "clinica", "laboratorio"],
    "Assinaturas": ["netflix", "spotify", "prime video", "disney", "youtube premium"],
    "Transferencias": ["pix", "transferencia", "ted", "doc"],
    "Salario": ["salario", "pagamento salario", "pro-labore", "folha"],
}


def normalizar_texto(texto):
    texto = str(texto).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(char for char in texto if not unicodedata.combining(char))


def normalizar_coluna(nome_coluna):
    texto = normalizar_texto(nome_coluna)
    return "".join(char for char in texto if char.isalnum())


def converter_valor(valor):
    texto = str(valor).strip()
    if not texto:
        return None

    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")

    return pd.to_numeric(texto, errors="coerce")


def categorizar(descricao):
    descricao_normalizada = normalizar_texto(descricao)

    for categoria, palavras_chave in MAPA_CATEGORIAS.items():
        if any(palavra in descricao_normalizada for palavra in palavras_chave):
            return categoria

    return "Outros"


def ler_planilha(arquivo):
    if hasattr(arquivo, "name"):
        nome_arquivo = arquivo.name
        sufixo = Path(nome_arquivo).suffix.lower()
    else:
        nome_arquivo = str(arquivo)
        sufixo = Path(arquivo).suffix.lower()

    if sufixo == ".csv":
        return pd.read_csv(arquivo)
    if sufixo in {".xlsx", ".xls"}:
        return pd.read_excel(arquivo)

    raise ValueError(
        "Formato nao suportado. Selecione um arquivo CSV ou Excel (.csv, .xlsx, .xls)."
    )


def padronizar_colunas(df):
    mapa_colunas = {}
    for coluna in df.columns:
        coluna_normalizada = normalizar_coluna(coluna)
        if coluna_normalizada == "data":
            mapa_colunas[coluna] = "data"
        elif coluna_normalizada == "descricao":
            mapa_colunas[coluna] = "descricao"
        elif coluna_normalizada in {"valor", "valorr", "valorrs"}:
            mapa_colunas[coluna] = "valor"
        elif coluna_normalizada == "tipo":
            mapa_colunas[coluna] = "tipo"
        elif coluna_normalizada == "categoria":
            mapa_colunas[coluna] = "categoria"

    return df.rename(columns=mapa_colunas)


def definir_tipo(linha):
    if "tipo" in linha and pd.notna(linha["tipo"]):
        tipo = normalizar_texto(linha["tipo"])
        if "credito" in tipo:
            return "Receita"
        if "debito" in tipo:
            return "Despesa"
    return "Receita" if linha["valor"] > 0 else "Despesa"


def carregar_extrato(arquivo):
    try:
        df = ler_planilha(arquivo)
    except pd.errors.EmptyDataError as exc:
        raise ValueError("A planilha nao possui dados legiveis.") from exc

    df = padronizar_colunas(df)
    colunas_faltantes = COLUNAS_OBRIGATORIAS - set(df.columns)
    if colunas_faltantes:
        faltantes = ", ".join(sorted(colunas_faltantes))
        raise ValueError(f"Colunas obrigatorias ausentes: {faltantes}")

    df["descricao"] = df["descricao"].astype(str).str.strip()
    df["valor"] = df["valor"].apply(converter_valor)
    df["data"] = pd.to_datetime(df["data"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["data", "descricao", "valor"]).copy()

    if df.empty:
        raise ValueError("Nenhum registro valido foi encontrado na planilha.")

    df["tipo"] = df.apply(definir_tipo, axis=1)
    df.loc[df["tipo"] == "Despesa", "valor"] = -df.loc[df["tipo"] == "Despesa", "valor"].abs()
    df.loc[df["tipo"] == "Receita", "valor"] = df.loc[df["tipo"] == "Receita", "valor"].abs()

    if "categoria" in df.columns:
        df["categoria"] = df["categoria"].fillna("").astype(str).str.strip()
        categorias_vazias = df["categoria"] == ""
        df.loc[categorias_vazias, "categoria"] = df.loc[categorias_vazias, "descricao"].apply(categorizar)
    else:
        df["categoria"] = df["descricao"].apply(categorizar)

    df["mes"] = df["data"].dt.to_period("M").astype(str)
    df["mes_referencia"] = df["data"].dt.strftime("%m/%Y")
    return df.sort_values("data").reset_index(drop=True)


def gerar_resumo(df):
    despesas = df[df["tipo"] == "Despesa"].copy()
    receitas = df[df["tipo"] == "Receita"].copy()

    total_receitas = receitas["valor"].sum()
    total_despesas = despesas["valor"].abs().sum()
    saldo = total_receitas - total_despesas

    return pd.DataFrame(
        {
            "Indicador": ["Receitas", "Despesas", "Saldo"],
            "Valor": [total_receitas, total_despesas, saldo],
        }
    )


def gastos_por_categoria(df):
    despesas = df[df["tipo"] == "Despesa"].copy()
    despesas["valor_abs"] = despesas["valor"].abs()
    return (
        despesas.groupby("categoria", as_index=False)["valor_abs"]
        .sum()
        .sort_values(by="valor_abs", ascending=False)
    )


def resumo_mensal(df):
    base = df.copy()
    base["receitas"] = base["valor"].where(base["tipo"] == "Receita", 0.0)
    base["despesas"] = base["valor"].where(base["tipo"] == "Despesa", 0.0).abs()

    mensal = (
        base.groupby("mes", as_index=False)[["receitas", "despesas"]]
        .sum()
        .sort_values("mes")
    )
    mensal["saldo"] = mensal["receitas"] - mensal["despesas"]
    mensal["variacao_receitas"] = mensal["receitas"].diff().fillna(0.0)
    mensal["variacao_despesas"] = mensal["despesas"].diff().fillna(0.0)
    mensal["variacao_saldo"] = mensal["saldo"].diff().fillna(0.0)
    return mensal


def comparacao_mes_a_mes(df):
    mensal = resumo_mensal(df)
    comparacao = mensal.copy()
    comparacao["receitas_mes_anterior"] = comparacao["receitas"].shift(1)
    comparacao["despesas_mes_anterior"] = comparacao["despesas"].shift(1)
    comparacao["saldo_mes_anterior"] = comparacao["saldo"].shift(1)
    comparacao["delta_receitas"] = comparacao["receitas"] - comparacao["receitas_mes_anterior"]
    comparacao["delta_despesas"] = comparacao["despesas"] - comparacao["despesas_mes_anterior"]
    comparacao["delta_saldo"] = comparacao["saldo"] - comparacao["saldo_mes_anterior"]
    return comparacao.fillna(0.0)


def gerar_excel(df):
    buffer = BytesIO()
    resumo = gerar_resumo(df)
    categorias = gastos_por_categoria(df)
    mensal = resumo_mensal(df)
    comparacao = comparacao_mes_a_mes(df)

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Lancamentos", index=False)
        resumo.to_excel(writer, sheet_name="Resumo Geral", index=False)
        categorias.to_excel(writer, sheet_name="Categorias", index=False)
        mensal.to_excel(writer, sheet_name="Resumo Mensal", index=False)
        comparacao.to_excel(writer, sheet_name="Comparacao Mensal", index=False)

    buffer.seek(0)
    return buffer.getvalue()


def salvar_grafico_categoria(df, pasta_saida):
    pasta_saida.mkdir(exist_ok=True)
    categorias = gastos_por_categoria(df)

    plt.figure(figsize=(10, 5))
    plt.bar(categorias["categoria"], categorias["valor_abs"])
    plt.title("Gastos por Categoria")
    plt.xlabel("Categoria")
    plt.ylabel("Valor gasto")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(pasta_saida / "gastos_por_categoria.png")
    plt.close()


def executar_cli(caminho_arquivo):
    df = carregar_extrato(caminho_arquivo)
    salvar_grafico_categoria(df, Path("graficos"))
    relatorio = gerar_excel(df)
    ARQUIVO_RELATORIO.write_bytes(relatorio)
    print(f"Planilha utilizada: {caminho_arquivo}")
    print(f"Relatorio gerado com sucesso: {ARQUIVO_RELATORIO}")
    print(gerar_resumo(df))


def main():
    if len(sys.argv) < 2:
        print("Informe o caminho da planilha: python extrato.py caminho_da_planilha.csv")
        sys.exit(1)

    caminho_arquivo = Path(sys.argv[1]).expanduser()
    if not caminho_arquivo.exists():
        print(f"Arquivo informado nao encontrado: {caminho_arquivo}")
        sys.exit(1)

    try:
        executar_cli(caminho_arquivo)
    except ValueError as exc:
        print(exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
