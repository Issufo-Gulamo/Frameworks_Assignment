# Autor: Issufo Gulamo
# Este script carrega, analisa e visualiza dados do CORD-19.
# Ele cria um aplicativo web interativo usando o Streamlit.

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re
from wordcloud import WordCloud

# --- Carregamento e Preparação de Dados ---
# A função st.cache_data armazena em cache o DataFrame para evitar recarregar o arquivo
# toda vez que o aplicativo é atualizado, o que melhora o desempenho.

@st.cache_data
def load_and_prepare_data():
    """Carrega, limpa e prepara os dados para análise."""
    try:
        df = pd.read_csv('metadata.csv', low_memory=False)
    except FileNotFoundError:
        st.error("Erro: O arquivo 'metadata.csv' não foi encontrado.")
        st.stop()
    
    # Limpando valores ausentes em colunas importantes
    df_clean = df.dropna(subset=['publish_time', 'journal', 'title', 'abstract']).copy()
    
    # Convertendo a coluna 'publish_time' para o tipo datetime
    df_clean['publish_time'] = pd.to_datetime(df_clean['publish_time'], errors='coerce')
    df_clean.dropna(subset=['publish_time'], inplace=True)
    
    # Extraindo o ano da data de publicação
    df_clean['year'] = df_clean['publish_time'].dt.year
    
    return df_clean

# --- Configuração do Aplicativo Streamlit ---
st.title("Explorador de Dados CORD-19")
st.write("Exploração simples de artigos de pesquisa sobre COVID-19.")
st.text("Desenvolvido por Issufo Gulamo")

# Carrega e prepara os dados apenas uma vez
df_clean = load_and_prepare_data()

# --- Visão Geral dos Dados ---
st.subheader('Visão Geral dos Dados')
col1, col2 = st.columns(2)
with col1:
    st.metric(label="Total de Artigos Analisados", value=df_clean.shape[0])
with col2:
    st.metric(label="Total de Colunas", value=df_clean.shape[1])

if st.checkbox('Mostrar uma amostra dos dados'):
    st.subheader('Amostra dos Dados')
    st.dataframe(df_clean.head())

# --- Widgets Interativos e Filtragem ---
st.markdown("---")
st.subheader("Análise e Visualizações")

min_year = int(df_clean['year'].min())
max_year = int(df_clean['year'].max())
year_range = st.slider(
    "Selecione um intervalo de anos para análise",
    min_value=min_year,
    max_value=max_year,
    value=(min(2019, max_year), max(2021, min_year))
)

filtered_df = df_clean[(df_clean['year'] >= year_range[0]) & (df_clean['year'] <= year_range[1])]

if not filtered_df.empty:
    # --- Visualização 1: Publicações por Ano ---
    st.write("#### 1. Número de Publicações por Ano")
    yearly_counts = filtered_df['year'].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=yearly_counts.index, y=yearly_counts.values, ax=ax, palette='viridis')
    ax.set_title('Publicações por Ano')
    ax.set_xlabel('Ano')
    ax.set_ylabel('Número de Publicações')
    ax.tick_params(axis='x', rotation=45)
    st.pyplot(fig)
    
    # --- Visualização 2: Top 10 Periódicos ---
    st.write("#### 2. Principais Periódicos")
    top_journals = filtered_df['journal'].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(y=top_journals.index, x=top_journals.values, ax=ax, palette='plasma')
    ax.set_title('Top 10 Periódicos por Contagem de Artigos')
    ax.set_xlabel('Número de Artigos')
    ax.set_ylabel('Periódico')
    plt.tight_layout()
    st.pyplot(fig)

    # --- Visualização 3: Nuvem de Palavras dos Títulos ---
    st.write("#### 3. Palavras Mais Frequentes em Títulos (Nuvem de Palavras)")
    all_titles = ' '.join(filtered_df['title'].str.lower().fillna('').tolist())
    
    stop_words = set(['the', 'and', 'of', 'in', 'a', 'to', 'for', 'with', 'on', 'is', 'as', 'by', 'an', 'that', 'from', 'at', 'this', 'are', 'was', 'were', 'it', 'be', 'has', 'have'])
    word_list = re.findall(r'\b\w+\b', all_titles)
    filtered_words = [word for word in word_list if word not in stop_words and len(word) > 2]
    
    word_counts = Counter(filtered_words)
    
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate_from_frequencies(word_counts)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    st.pyplot(fig)

else:
    st.warning("Nenhum dado encontrado para o intervalo de anos selecionado. Por favor, ajuste o controle deslizante.")