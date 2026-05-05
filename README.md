# Elasticsearch RAG PoC

Elasticsearch と Azure OpenAI を使った 簡易RAGの検証用リポジトリです。

サンプルドキュメントをチャンク化して Elasticsearch にベクトル登録し、  
質問に関連する文書を検索したうえで Azure OpenAI のチャットモデルに回答を生成させます。

## Features

- LangChain による RAG チェーンの構築
- Elasticsearch へのベクトルインデックス登録
- Retriever による関連チャンク検索
- Azure OpenAI による回答生成
- Docker によるローカル Elasticsearch 起動

## Tech Stack

- Python 3.12
- Elasticsearch 8.x
- LangChain
- langchain-elasticsearch
- Azure OpenAI
- Docker

## Repository Structure

```text
.
├── main.py                         # RAG PoC のメイン実装
├── boot_elasticsearch_docker.sh    # Elasticsearch を Docker で起動するスクリプト
├── pyproject.toml                  # uv / Python プロジェクト設定
├── requirements.txt                # pip 用依存関係
├── uv.lock                         # uv lock file
└── README.md
```

## Prerequisites

- Python 3.12
- Docker
- Azure OpenAI リソース
- Azure OpenAI のチャットモデルデプロイメント
- Azure OpenAI の Embeddings モデルデプロイメント

## Setup

### 1. Clone

```bash
git clone <repository-url>
cd poc-002-elasticsearch-rag
```

### 2. Install Dependencies

uv を使う場合:

```bash
uv add -r requirements.txt
```


### 3. Configure Environment Variables

プロジェクトルートに `.env` を作成します。

```env
AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_API_VERSION=<your-api-version>
AZURE_OPENAI_MODEL_DEPLOYMENT_NAME=<your-chat-model-deployment-name>
AZURE_OPENAI_MODEL_EMBEDDING_LARGE=<your-embedding-model-deployment-name>

ES_URL=http://localhost:9200
ES_INDEX_NAME=rag_documents
```

`.env` は `.gitignore` に含めてください。

### 4. Start Elasticsearch

```bash
./boot_elasticsearch_docker.sh
```

起動確認:

```bash
curl http://localhost:9200
```

コンテナ名 `elasticsearch` が既に使われている場合は、既存コンテナを停止・削除してから再実行してください。

```bash
docker rm -f elasticsearch
./boot_elasticsearch_docker.sh
```

## Run

```bash
source .venv/bin/activate
uv run main.py
```

※事前にuvのインストールが必要


実行すると、以下の流れで RAG の動作を確認できます。

1. サンプルドキュメントを作成
2. ドキュメントをチャンク化
3. Elasticsearch にインデックス登録
4. 質問に関連するチャンクを検索
5. Azure OpenAI で回答を生成

## Example Questions

`main.py` では以下の質問を実行します。

```text
RAGとは何ですか？
Elasticsearchの検索の特徴を教えてください
Azure OpenAIの強みは何ですか？
```

## 結果
```
チャンク数: 5
✅ Elasticsearchへのインデックス登録完了

==================================================
質問: RAGとは何ですか？
==================================================
📄 取得されたドキュメント数: 3
  [1] rag_intro.txt: RAG（Retrieval Augmented Generation）は外部知識ベースから関連情報を...
  [2] rag_intro.txt: RAG（Retrieval Augmented Generation）は外部知識ベースから関連情報を...
  [3] rag_intro.txt: RAG（Retrieval Augmented Generation）は外部知識ベースから関連情報を...

💬 回答:
RAG（Retrieval Augmented Generation）は、外部知識ベースから関連情報を取得し、LLMの回答精度を高める手法です。ハルシネーション（幻覚）の抑制に効果的です。

==================================================
質問: Elasticsearchの検索の特徴を教えてください
==================================================
📄 取得されたドキュメント数: 3
  [1] elasticsearch_intro.txt: ElasticsearchはApache Luceneベースの分散型検索エンジンです。全文検索とベク...
  [2] elasticsearch_intro.txt: ElasticsearchはApache Luceneベースの分散型検索エンジンです。全文検索とベク...
  [3] elasticsearch_intro.txt: ElasticsearchはApache Luceneベースの分散型検索エンジンです。全文検索とベク...

💬 回答:
Elasticsearchの検索の特徴は、全文検索とベクター検索の両方をサポートしており、ハイブリッド検索が可能な点です。 এছอกจากนี้、Apache Luceneベースの分散型検索エンジンです。

==================================================
質問: Azure OpenAIの強みは何ですか？
==================================================
📄 取得されたドキュメント数: 3
  [1] azure_openai_intro.txt: Azure OpenAIはMicrosoftのクラウドサービスでOpenAIのGPTモデルを提供しま...
  [2] azure_openai_intro.txt: Azure OpenAIはMicrosoftのクラウドサービスでOpenAIのGPTモデルを提供しま...
  [3] azure_openai_intro.txt: Azure OpenAIはMicrosoftのクラウドサービスでOpenAIのGPTモデルを提供しま...

💬 回答:
Azure OpenAIの強みは、エンタープライズ向けのセキュリティとコンプライアンスです。
```

## Notes

- このリポジトリは PoC 用です。実運用では PDF、社内文書、Web ページなどの外部データを読み込む処理を追加してください。
- 現在のサンプルでは、実行ごとに同じサンプルドキュメントを Elasticsearch に登録します。
- `boot_elasticsearch_docker.sh` では検証を簡単にするため、Elasticsearch のセキュリティを無効化しています。本番環境では認証・TLS・権限設定を有効にしてください。

## Troubleshooting

### Elasticsearch に接続できない

Elasticsearch コンテナが起動しているか確認します。

```bash
docker ps
curl http://localhost:9200
```

### Azure OpenAI の認証エラーが出る

`.env` の以下の値を確認してください。

- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_API_VERSION`
- `AZURE_OPENAI_MODEL_DEPLOYMENT_NAME`
- `AZURE_OPENAI_MODEL_EMBEDDING_LARGE`

### インデックスを作り直したい

検証用インデックスを削除してから再実行します。

```bash
curl -X DELETE http://localhost:9200/rag_documents
uv run main.py
```
