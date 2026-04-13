## RAG with ElasticSearch
### ElasticSearch (Docker)

#### 🎯 目的
ElasticSearchによるRAGを検証

#### 🗒️ 🐳 Docker
1. トークン発行
```bash
$ docker compose up -d elasticsearch
```

1. 起動待ち  
1. トークン発行  
```bash
$ curl -u elastic:changeme123 \
  -X POST "http://localhost:9200/_security/service/elastic/kibana/credential/token/kibana-token"
```

1. 上記レスポンスのvalueをトークンに使用  
1. 全体起動  
```bash
$ docker compose up -d
```

### RAG
### 🏁 結果

[TODO]  
