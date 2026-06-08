# Dashboard de Extratos Financeiros

Aplicação em Python com interface em Streamlit para transformar extratos bancários em um painel financeiro simples, visual e útil para tomada de decisão.

O projeto foi pensado para um usuário não técnico: basta carregar uma planilha em `CSV`, `XLSX` ou `XLS`, e o sistema organiza os lançamentos, categoriza despesas automaticamente, gera comparações mensais e exporta um relatório estruturado em Excel.

## Visão do produto

Este projeto resolve um problema comum de rotina: extratos bancários normalmente vêm em formatos pouco amigáveis para análise. O app padroniza colunas, interpreta crédito e débito, classifica lançamentos por palavras-chave e entrega uma visão consolidada de receitas, despesas e saldo.

Mais do que um script, a proposta aqui é mostrar capacidade de transformar uma necessidade operacional em uma experiência de uso objetiva, com foco em usabilidade, tratamento de erros e entrega de valor rápido.

## Principais funcionalidades

- Upload de planilhas em `CSV`, `XLSX` e `XLS`
- Dashboard interativo com Streamlit
- Categorização automática por palavras-chave
- Resumo geral de receitas, despesas e saldo
- Relatório mensal
- Comparação mês a mês
- Gráficos de receitas x despesas, saldo e gastos por categoria
- Exportação em Excel com abas organizadas
- Tratamento de erros para arquivos inválidos ou incompletos

## Stack utilizada

- `Python 3.14`
- `Streamlit`
- `Pandas`
- `Matplotlib`
- `OpenPyXL`

## Arquitetura do projeto

```text
.
|-- app.py               # Interface web em Streamlit
|-- extrato.py           # Regras de negócio, leitura, limpeza e análise
|-- extrato_exemplo.csv  # Arquivo de exemplo seguro para demonstração
|-- requirements.txt     # Dependências do projeto
|-- .gitignore           # Proteção contra upload de dados reais e artefatos
```

Separar `app.py` da lógica de negócio em `extrato.py` foi uma decisão intencional para melhorar manutenção, reaproveitamento e testabilidade. Isso permite usar a mesma base tanto na interface web quanto via linha de comando.

## Como executar localmente

### 1. Clonar o repositório

```bash
git clone <url-do-repositorio>
cd Extrato
```

### 2. Instalar dependências

```bash
python -m pip install -r requirements.txt
```

### 3. Executar o dashboard

```bash
python -m streamlit run app.py
```

Se você estiver usando o interpretador que foi configurado neste projeto no Windows:

```powershell
& "C:\Users\rafae\AppData\Local\Programs\Python\Python314\python.exe" -m streamlit run app.py
```

## Como usar

1. Abra o app no navegador.
2. Faça upload da planilha do extrato.
3. Visualize os indicadores e gráficos.
4. Filtre os meses desejados na barra lateral.
5. Baixe o relatório consolidado em Excel.

## Formato esperado da planilha

O sistema aceita variações nos nomes das colunas, desde que consiga mapear os campos essenciais:

- `data`
- `descricao`
- `valor`

Ele também reconhece colunas como:

- `Data`
- `Descricao`
- `Tipo`
- `Categoria`
- `Valor(R$)`

Um exemplo de arquivo está disponível em [extrato_exemplo.csv](./extrato_exemplo.csv).

## Decisões técnicas relevantes

### 1. Normalização de colunas

Os nomes das colunas são padronizados para reduzir dependência de layout específico de banco. Isso aumenta a robustez do app diante de arquivos reais.

### 2. Categorização automática

As categorias são inferidas por palavras-chave, o que entrega valor imediato sem exigir cadastro manual do usuário.

### 3. Camada de análise reutilizável

As funções de leitura, transformação, resumo mensal, comparação e exportação foram centralizadas em `extrato.py`, reduzindo acoplamento com a interface.

### 4. Segurança para publicação

O projeto usa `.gitignore` para impedir que extratos reais, relatórios gerados e gráficos locais sejam enviados ao repositório por engano.

## Qualidade e preocupação com experiência

Este projeto demonstra:

- preocupação com experiência de usuário
- tratamento de erros e mensagens amigáveis
- separação entre interface e regra de negócio
- estrutura pronta para evolução
- cuidado com dados sensíveis antes de publicação

## Próximos passos

- permitir edição manual de categorias na interface
- adicionar persistência de regras de categorização
- criar testes automatizados para parsing e cálculos
- publicar uma demo online
- evoluir o visual com identidade de produto mais forte

## Observação sobre dados

Os arquivos financeiros reais do ambiente local não fazem parte do repositório público. Para demonstração e portfólio, utilize apenas arquivos anonimizados ou o [extrato_exemplo.csv](./extrato_exemplo.csv).

## Contato

Se este projeto chamou sua atenção, fico à disposição para conversar sobre:

- desenvolvimento de produtos em Python
- automação de rotinas financeiras e operacionais
- construção de dashboards e ferramentas internas
- melhoria de experiência para usuários não técnicos
