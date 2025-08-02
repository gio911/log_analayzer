import json
from datetime import datetime
import pytest
from log_analyzer import LogAnalyzer, main
import sys
from unittest.mock import MagicMock

@pytest.fixture
def sample_logs(tmp_path):
    """Создаём временный лог-файл с тестовыми данными."""
    log_data = [
        {
            "@timestamp": "2025-08-02T12:00:00",
            "url": "/api/homeworks/?user=1",
            "response_time": 0.1,
            "http_user_agent": "Mozilla/5.0"
        },
        {
            "@timestamp": "2025-08-02T12:05:00",
            "url": "/api/homeworks/?user=2",
            "response_time": 0.2,
            "http_user_agent": "Mozilla/5.0"
        },
        {
            "@timestamp": "2025-08-01T11:00:00",
            "url": "/api/context/?id=123",
            "response_time": 0.5,
            "http_user_agent": "curl/7.64.1"
        }
    ]
    log_file = tmp_path / "test.log"
    with open(log_file, "w") as f:
        for entry in log_data:
            f.write(json.dumps(entry) + "\n")
    return log_file


def test_parse_logs_without_date(sample_logs):
    analyzer = LogAnalyzer()
    data = analyzer.parse_logs([sample_logs])

    # Проверяем, что логи разобрались
    assert "/api/homeworks/" in data['endpoints']
    assert data['user_agents']["Mozilla/5.0"] == 2
    assert data['user_agents']["curl/7.64.1"] == 1


def test_parse_logs_with_date_filter(sample_logs):
    analyzer = LogAnalyzer()
    date_filter = datetime.strptime("2025-08-02", "%Y-%m-%d").date()
    data = analyzer.parse_logs([sample_logs], date_filter)

    # Должны остаться только записи с 2025-08-02
    assert "/api/context/" not in data['endpoints']
    assert data['user_agents']["Mozilla/5.0"] == 2
    assert "curl/7.64.1" not in data['user_agents']


def test_generate_average_report(sample_logs):
    analyzer = LogAnalyzer()
    data = analyzer.parse_logs([sample_logs])
    report = analyzer.generate_average_report(data)

    # Проверяем, что отчёт по среднему времени содержит правильные данные
    assert any(row[0] == "/api/homeworks/" and row[2] == 0.15 for row in report)


def test_generate_user_agents_report(sample_logs):
    analyzer = LogAnalyzer()
    data = analyzer.parse_logs([sample_logs])
    report = analyzer.generate_user_agents_report(data)

    # Проверяем, что сортировка по количеству работает
    assert report[0][0] == "Mozilla/5.0"
    assert report[0][1] == 2


def test_main_average(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "--file", "fake.log", "--report", "average", "--date", "2025-01-01"])

    # Возвращаем список списков (как будто табличные строки)
    fake_analyzer = MagicMock()
    fake_analyzer.parse_logs.return_value = [["/api/v1", 10, 0.5]]
    fake_analyzer.generate_report.return_value = [["/api/v1", 10, 0.5]]
    monkeypatch.setattr("log_analyzer.LogAnalyzer", lambda: fake_analyzer)

    main()

    captured = capsys.readouterr()
    assert "/api/v1" in captured.out

def test_main_user_agents(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "--file", "fake.log", "--report", "user_agents"])

    fake_analyzer = MagicMock()
    fake_analyzer.parse_logs.return_value = [["Mozilla", 5]]
    fake_analyzer.generate_report.return_value = [["Mozilla", 5]]
    monkeypatch.setattr("log_analyzer.LogAnalyzer", lambda: fake_analyzer)

    main()

    captured = capsys.readouterr()
    assert "Mozilla" in captured.out

def test_main_without_date(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["prog", "--file", "fake.log", "--report", "average"])

    fake_analyzer = MagicMock()
    fake_analyzer.parse_logs.return_value = [["/api/v2", 1, 0.1]]
    fake_analyzer.generate_report.return_value = [["/api/v2", 1, 0.1]]
    monkeypatch.setattr("log_analyzer.LogAnalyzer", lambda: fake_analyzer)

    main()
    captured = capsys.readouterr()
    assert "/api/v2" in captured.out