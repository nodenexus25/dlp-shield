from elasticsearch import Elasticsearch

es = Elasticsearch("http://localhost:9200")

def index_login_log(log: dict):
    es.index(index="login_logs", body=log)
