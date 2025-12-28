# Система управления данными сервисного центра ремонта электроники

Проект реализует комплексную систему управления данными для предметной области **«Сервисный центр ремонта электроники»**:
- реляционная БД **PostgreSQL** с ограничениями целостности и индексами;
- **REST API** на **FastAPI** для работы с данными (клиенты, устройства, обращения, ремонты, списание запчастей);
- интеграция данных из **CSV** (поставки) в стейдж-слой `stg_*` и обновление остатков;
- интеграция с внешним **Warranty API** (в проекте — отдельный mock-сервис);
- аналитические отчёты (среднее время ремонта, распределение статусов, топ расходуемых запчастей, доля WAITING_PART, узкие места);
- онтология (OWL) и экспорт данных в **RDF/Turtle**.

## 1) Быстрый старт (Docker Compose)

Требования: **Docker** + **Docker Compose**.

```bash
docker compose up --build
```

После запуска:
- Swagger/OpenAPI: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432` (DB: `sc_db`, user: `sc_user`, pass: `sc_pass`)
- Mock Warranty API: `http://localhost:8001`

> При первом старте Postgres автоматически выполняет DDL-скрипты из `db/init/`:
> - `00_schema.sql` — таблицы, ограничения, индексы, триггеры
> - `01_views.sql` — витрина `v_repairs_enriched`
> - `02_seed.sql` — демо-данные

## 2) Основные REST эндпоинты

### CRUD (операционные данные)
- `POST /customers`, `GET /customers`, `GET /customers/{id}`
- `POST /devices`, `GET /devices`, `GET /devices/{id}`
- `POST /tickets`, `GET /tickets`
- `POST /technicians`, `GET /technicians`
- `POST /suppliers`, `GET /suppliers`
- `POST /parts`, `GET /parts`
- `POST /repairs`, `GET /repairs`, `GET /repairs/{id}`
- `PATCH /repairs/{id}/status`
- `POST /repairs/{id}/parts` — списание запчастей (остаток уменьшается триггером в БД)
- `POST /repairs/{id}/close` — закрытие ремонта

### Интеграция
- `POST /integration/deliveries/upload` — загрузка CSV поставки, запись в `stg_deliveries`, обработка (upsert suppliers/parts + увеличение `parts.stock_qty`)
- `POST /integration/warranty/sync` — запрос гарантий по всем устройствам и запись в `stg_warranty`

### Аналитика
- `GET /analytics/avg-repair-time`
- `GET /analytics/status-distribution`
- `GET /analytics/top-parts?limit=10`
- `GET /analytics/waiting-part-share`
- `GET /analytics/bottlenecks`

### Экспорт
- `GET /export/json` — экспорт основных таблиц в JSON (демонстрация обмена/бэкапа)
- `GET /export/rdf` — экспорт онтологии + данных в Turtle (TTL)

### Витрина (обогащённые ремонты)
- `GET /reports/repairs-enriched?limit=100` — чтение `v_repairs_enriched`

## 3) CSV формат поставок

Пример файла: `data/sample_deliveries.csv`

Обязательные колонки:
- `supplier_name`
- `sku`
- `part_name`
- `qty`
- `price`

Необязательная:
- `delivered_at`

## 4) CLI-скрипты (альтернатива API)

В контейнере API или локально (при настроенном окружении):

```bash
python -m app.etl.load_deliveries data/sample_deliveries.csv
python -m app.etl.sync_warranty
python -m app.etl.export_json --out export.json
python -m app.etl.export_rdf --out service_center.ttl
```

## 5) Демо сценарий

(Требуется `jq` для красивого вывода)

```bash
bash scripts/demo.sh
```

## 6) Примечания по целостности

- `customers.email` — UNIQUE  
- `devices.serial_no` — UNIQUE  
- `parts.sku` — UNIQUE  
- индекс по `repair_orders(status)`, `devices(serial_no)`, `parts(sku)`  
- триггер на `repair_part` автоматически уменьшает `parts.stock_qty` при списании и не позволит уйти в отрицательный остаток

