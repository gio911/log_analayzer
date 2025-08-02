# Название проекта

Анализатор файлов логирования

## Установка

**Создание виртуального окружения**

python3.11 -m venv .venv

**Переходим в виртуальное окружение**

source .venv/bin/activate

**Установка зависимостей**

```bash
pip install -r requirements.txt
```

## **Запуск проекта**

**3 варианта запуска проекта**

python log_analyzer.py --file logs/*.log --report average

![Скриншот среднего значения](images/average_report.png)

python log_analyzer.py --file logs/*.log --report average --date 2025-22-06

![Скриншот среднего значения](images/average_report.png)

python log_analyzer.py --file logs/*.log --report user_agents

![Скриншот среднего значения](images/user_agents_report.png)

## Запуск тестов

python -m pytest
