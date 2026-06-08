from __future__ import annotations

from io import BytesIO

import streamlit as st

from extrato import (
    carregar_extrato,
    comparacao_mes_a_mes,
    gastos_por_categoria,
    gerar_excel,
    gerar_resumo,
    resumo_mensal,
)


st.set_page_config(
    page_title="Dashboard de Extratos",
    page_icon=":bar_chart:",
    layout="wide",
)


MENSAGEM_ERRO_PADRAO = (
    "Nao foi possivel processar a planilha enviada. "
    "Revise o formato do arquivo e tente novamente."
)


def formatar_moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_tabela(df, colunas_monetarias):
    tabela = df.copy()
    for coluna in colunas_monetarias:
        if coluna in tabela.columns:
            tabela[coluna] = tabela[coluna].apply(formatar_moeda)
    return tabela


def renderizar_metricas(df):
    resumo = gerar_resumo(df).set_index("Indicador")["Valor"]
    col1, col2, col3 = st.columns(3)
    col1.metric("Receitas", formatar_moeda(resumo["Receitas"]))
    col2.metric("Despesas", formatar_moeda(resumo["Despesas"]))
    col3.metric("Saldo", formatar_moeda(resumo["Saldo"]))


def renderizar_graficos(df):
    mensal = resumo_mensal(df)
    categorias = gastos_por_categoria(df)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Receitas x Despesas por mes")
        grafico_mensal = mensal.set_index("mes")[["receitas", "despesas"]]
        st.bar_chart(grafico_mensal)

    with col2:
        st.subheader("Despesas por categoria")
        if categorias.empty:
            st.info("Nao ha despesas no periodo selecionado.")
        else:
            grafico_categoria = categorias.set_index("categoria")["valor_abs"]
            st.bar_chart(grafico_categoria)

    st.subheader("Evolucao do saldo")
    st.line_chart(mensal.set_index("mes")["saldo"])


def renderizar_tabelas(df):
    mensal = resumo_mensal(df)
    comparacao = comparacao_mes_a_mes(df)
    categorias = gastos_por_categoria(df)

    aba1, aba2, aba3 = st.tabs(
        ["Resumo mensal", "Comparacao mes a mes", "Lancamentos e categorias"]
    )

    with aba1:
        tabela_mensal = formatar_tabela(
            mensal,
            [
                "receitas",
                "despesas",
                "saldo",
                "variacao_receitas",
                "variacao_despesas",
                "variacao_saldo",
            ],
        )
        st.dataframe(
            tabela_mensal,
            width="stretch",
        )

    with aba2:
        tabela_comparacao = formatar_tabela(
            comparacao,
            [
                "receitas",
                "despesas",
                "saldo",
                "receitas_mes_anterior",
                "despesas_mes_anterior",
                "saldo_mes_anterior",
                "delta_receitas",
                "delta_despesas",
                "delta_saldo",
            ],
        )
        st.dataframe(
            tabela_comparacao,
            width="stretch",
        )

    with aba3:
        st.markdown("**Categorias automaticas**")
        tabela_categorias = formatar_tabela(categorias, ["valor_abs"])
        st.dataframe(
            tabela_categorias,
            width="stretch",
        )
        st.markdown("**Lancamentos analisados**")
        tabela_lancamentos = formatar_tabela(df, ["valor"])
        st.dataframe(
            tabela_lancamentos,
            width="stretch",
        )


def main():
    st.title("Dashboard de Extratos")
    st.caption("Upload simples de planilha para usuarios nao tecnicos.")

    arquivo = st.file_uploader(
        "Selecione a planilha do extrato",
        type=["csv", "xlsx", "xls"],
        help="Arquivos aceitos: CSV, XLSX e XLS.",
    )

    if arquivo is None:
        st.info("Carregue uma planilha para iniciar a analise.")
        return

    try:
        df = carregar_extrato(arquivo)
    except ValueError as exc:
        st.error(str(exc))
        return
    except Exception as exc:
        st.error(MENSAGEM_ERRO_PADRAO)
        with st.expander("Detalhes tecnicos"):
            st.code(str(exc))
        return

    meses = sorted(df["mes"].unique())
    st.sidebar.header("Filtros")
    meses_selecionados = st.sidebar.multiselect(
        "Meses para analisar",
        options=meses,
        default=meses,
    )

    if not meses_selecionados:
        st.warning("Selecione pelo menos um mes para continuar.")
        return

    df_filtrado = df[df["mes"].isin(meses_selecionados)].copy()
    if df_filtrado.empty:
        st.warning("Nao ha dados para os filtros escolhidos.")
        return

    renderizar_metricas(df_filtrado)
    renderizar_graficos(df_filtrado)
    renderizar_tabelas(df_filtrado)

    arquivo_excel = gerar_excel(df_filtrado)
    st.download_button(
        "Baixar relatorio em Excel",
        data=BytesIO(arquivo_excel),
        file_name="relatorio_extrato.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    main()
