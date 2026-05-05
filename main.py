"""
ElasticSearch × Azure OpenAI RAG実装
- ドキュメントのインデックス登録
- ハイブリッド検索（ベクター + キーワード）
- Azure OpenAI GPT-5.4による回答生成
"""

import os
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_elasticsearch import ElasticsearchStore, DenseVectorStrategy

load_dotenv()

# ──────────────────────────────────────────
# 1. Azure OpenAI クライアント初期化
# ──────────────────────────────────────────
llm = AzureChatOpenAI(
    azure_deployment=os.getenv("AZURE_OPENAI_MODEL_DEPLOYMENT_NAME"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    # temperature=0.0,
)

embeddings = AzureOpenAIEmbeddings(
    azure_deployment=os.getenv("AZURE_OPENAI_MODEL_EMBEDDING_LARGE"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

# ──────────────────────────────────────────
# 2. ドキュメント準備（PoCなのでサンプルテキスト）
#    実運用では PDFや社内ドキュメントを読み込む
# ──────────────────────────────────────────
sample_docs = [
    Document(
        page_content="Pythonはシンプルな文法を持つ汎用プログラミング言語です。AIや機械学習の分野で広く使われています。",
        metadata={"source": "python_intro.txt", "page": 1}
    ),
    Document(
        page_content="LangChainはLLMを使ったアプリケーション構築のためのフレームワークです。RAG、エージェント、チェーンなどの概念を提供します。",
        metadata={"source": "langchain_intro.txt", "page": 1}
    ),
    Document(
        page_content="RAG（Retrieval Augmented Generation）は外部知識ベースから関連情報を取得し、LLMの回答精度を高める手法です。ハルシネーション（幻覚）の抑制に効果的です。",
        metadata={"source": "rag_intro.txt", "page": 1}
    ),
    Document(
        page_content="ElasticsearchはApache Luceneベースの分散型検索エンジンです。全文検索とベクター検索の両方をサポートし、ハイブリッド検索が可能です。",
        metadata={"source": "elasticsearch_intro.txt", "page": 1}
    ),
    Document(
        page_content="Azure OpenAIはMicrosoftのクラウドサービスでOpenAIのGPTモデルを提供します。エンタープライズ向けのセキュリティとコンプライアンスが特徴です。",
        metadata={"source": "azure_openai_intro.txt", "page": 1}
    ),
]

# ──────────────────────────────────────────
# 3. テキスト分割（チャンキング）
#    長いドキュメントを小さな塊に分割する
# ──────────────────────────────────────────
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,      # 1チャンクの最大文字数
    chunk_overlap=50,    # チャンク間の重複（文脈の途切れを防ぐ）
)
split_docs = text_splitter.split_documents(sample_docs)
print(f"チャンク数: {len(split_docs)}")

# ──────────────────────────────────────────
# 4. ElasticSearchへのインデックス登録
#    DenseVectorStrategy(hybrid=True) でハイブリッド検索を有効化
# ──────────────────────────────────────────
vector_store = ElasticsearchStore.from_documents(
    documents=split_docs,
    embedding=embeddings,
    es_url=os.getenv("ES_URL", "http://localhost:9200"),
    index_name=os.getenv("ES_INDEX_NAME", "rag_documents"),
    strategy=DenseVectorStrategy(),
)
print("✅ Elasticsearchへのインデックス登録完了")

# ──────────────────────────────────────────
# 5. Retriever（検索器）の設定
#    ユーザーの質問に対して関連チャンクを返す
# ──────────────────────────────────────────
retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}  # 上位3件のチャンクを取得
)

# ──────────────────────────────────────────
# 6. RAGプロンプトの設計
# ──────────────────────────────────────────
prompt = ChatPromptTemplate.from_template("""
以下のコンテキスト情報のみを使って質問に答えてください。
コンテキストに情報がない場合は「情報が見つかりません」と回答してください。

コンテキスト:
{context}

質問: {question}

回答:
""")

def format_docs(docs):
    """取得したドキュメントを文字列に変換"""
    return "\n\n".join([
        f"[出典: {doc.metadata.get('source', '不明')}]\n{doc.page_content}"
        for doc in docs
    ])

# ──────────────────────────────────────────
# 7. RAGチェーンの組み立て（LCEL記法）
# ──────────────────────────────────────────
rag_chain = (
    {
        "context": retriever | format_docs,  # 検索 → フォーマット
        "question": RunnablePassthrough()     # 質問をそのまま通す
    }
    | prompt        # プロンプトに埋め込む
    | llm           # LLMで回答生成
    | StrOutputParser()  # 文字列に変換
)

# ──────────────────────────────────────────
# 8. 実行テスト
# ──────────────────────────────────────────
if __name__ == "__main__":
    questions = [
        "RAGとは何ですか？",
        "Elasticsearchの検索の特徴を教えてください",
        "Azure OpenAIの強みは何ですか？",
    ]
    
    for q in questions:
        print(f"\n{'='*50}")
        print(f"質問: {q}")
        print(f"{'='*50}")
        
        # 参照ドキュメントの確認（デバッグ用）
        retrieved_docs = retriever.invoke(q)
        print(f"📄 取得されたドキュメント数: {len(retrieved_docs)}")
        for i, doc in enumerate(retrieved_docs):
            print(f"  [{i+1}] {doc.metadata.get('source')}: {doc.page_content[:50]}...")
        
        # RAG回答生成
        answer = rag_chain.invoke(q)
        print(f"\n💬 回答:\n{answer}")