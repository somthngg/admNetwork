# ЛР1. Отказоустойчивый кластер PostgreSQL

[Отчёт о лабораторной работе (PDF)](ЛР1.pdf)

## Архитектура кластера

```mermaid
flowchart TD
    A["Клиент"] --> B["HAProxy :5432"]
    B -->|Запросы| C["pg-master · Leader"]
    B -.->|Проверка роли| D["pg-slave · Replica"]
    C -->|Репликация WAL| D
    C --- E["ZooKeeper :2181"]
    D --- E
```

На каждом узле PostgreSQL запущен Patroni. HAProxy проверяет роли узлов и направляет подключения на текущего лидера. При его отказе Patroni автоматически назначает нового лидера.

## Структура проекта

| Файл | Назначение |
|---|---|
| [Dockerfile](Dockerfile) | Сборка образа PostgreSQL с Patroni |
| [docker-compose.yml](docker-compose.yml) | Конфигурация контейнеров, портов и томов |
| [postgres0.yml](postgres0.yml) | Конфигурация Patroni первого узла |
| [postgres1.yml](postgres1.yml) | Конфигурация Patroni второго узла |
| [haproxy.cfg](haproxy.cfg) | Проверка ролей узлов и маршрутизация подключений |
