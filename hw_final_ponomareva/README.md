# Итоговое ДЗ

## Выполнено
1) Развернут кластер MongoDB с шардингом в Yandex Cloud:
- `cfg` — config server (порт 27019, replSet `cfgReplSet`)
- `sh1` — shard1 (порт 27018, replSet `shard1`)
- `sh2` — shard2 (порт 27018, replSet `shard2`)
- `mongos-app` — mongos router (порт 27017)

2) В базе `uni` созданы и зашардированы коллекции:
- `students`
- `events`
- `enrollments`

Shard key: `{ student_id: "hashed" }`

3) Консольный Python-интерфейс для работы с БД: `app/app.py`.

4) Нагрузочное тестирование YCSB (workload A/B/C). Логи лежат в `loadtest/`.

---

## Структура репозитория
- README.md — инструкция по запуску и содержимое проекта
- app/
  - app.py — консольное приложение на Python 
- report/
  - REPORT.md — отчёт (описание кластера, шардинга, результаты YCSB)
- loadtest/
  - ycsb_load_a_100k.txt — результат загрузки данных (YCSB load, workload A)
  - ycsb_run_a_100k.txt — результаты workload A (run)
  - ycsb_run_b_100k.txt — результаты workload B (run)
  - ycsb_run_c_100k.txt — результаты workload C (run)

---

## Запуск Python CLI
Приложение запускается на VM `mongos-app` и подключается к `mongos` по адресу `mongodb://127.0.0.1:27017`.

### Установка зависимостей
```bash
sudo apt-get update
sudo apt-get install -y python3-pip
pip3 install pymongo
````

### Запуск

```bash
python3 app/app.py
```

---

## YCSB нагрузка

Тесты запускались через mongos:
`mongodb://127.0.0.1:27017/ycsb?w=1`

### Workload A (load + run)

```bash
cd ~/YCSB

# load
./bin/ycsb load mongodb -s -P workloads/workloada \
  -p mongodb.url="mongodb://127.0.0.1:27017/ycsb?w=1" \
  -p recordcount=100000 \
  -p operationcount=100000 > ~/ycsb_load_a_100k.txt

# run
./bin/ycsb run mongodb -s -P workloads/workloada \
  -p mongodb.url="mongodb://127.0.0.1:27017/ycsb?w=1" \
  -p recordcount=100000 \
  -p operationcount=100000 > ~/ycsb_run_a_100k.txt
```

### Workload B (run)

```bash
cd ~/YCSB
./bin/ycsb run mongodb -s -P workloads/workloadb \
  -p mongodb.url="mongodb://127.0.0.1:27017/ycsb?w=1" \
  -p recordcount=100000 \
  -p operationcount=100000 > ~/ycsb_run_b_100k.txt
```

### Workload C (run)

```bash
cd ~/YCSB
./bin/ycsb run mongodb -s -P workloads/workloadc \
  -p mongodb.url="mongodb://127.0.0.1:27017/ycsb?w=1" \
  -p recordcount=100000 \
  -p operationcount=100000 > ~/ycsb_run_c_100k.txt
```

Результаты прогонов лежат в `loadtest/`.

