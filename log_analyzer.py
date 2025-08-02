
import argparse
import json
from collections import defaultdict
from datetime import datetime
from statistics import mean
from tabulate import tabulate


class LogAnalyzer:
    def __init__(self):
        # Словарь: тип отчёта - функция для его генерации
        self.report_types = {
            'average': self.generate_average_report,
            'user_agents': self.generate_user_agents_report
        }

    def parse_logs(self, file_paths, date_filter=None):
        """Чтение логов и накопление данных."""
        endpoints = defaultdict(list)      # URL - список времен отклика
        user_agents = defaultdict(int)     # User-Agent - количество запросов

        for file_path in file_paths:
            with open(file_path, 'r') as file:
                for line in file:
                    try:
                        log_entry = json.loads(line)
                    except json.JSONDecodeError:
                        continue  # Пропускаем кривые строки

                    # Фильтр по дате
                    if date_filter:
                        log_date = datetime.fromisoformat(log_entry['@timestamp']).date()
                        if log_date != date_filter:
                            continue

                    # Сохраняем время отклика
                    url = log_entry.get('url', '')
                    endpoint = url.split('?')[0]
                    if 'response_time' in log_entry:
                        endpoints[endpoint].append(log_entry['response_time'])
                    # Сохраняем User-Agent
                    if 'http_user_agent' in log_entry:
                        user_agents[log_entry['http_user_agent']] += 1
        #  {'/api/context/...': [0.024]}   {'http_user_agent': 1}         
        return {'endpoints': endpoints, 'user_agents': user_agents}

    def generate_report(self, data, report_type):
        """Вызывает нужный метод генерации отчёта."""
        if report_type not in self.report_types:
            raise ValueError(f"Неизвестный тип отчета: {report_type}")
        return self.report_types[report_type](data)

    def generate_average_report(self, data):
        """Среднее время отклика по каждому endpoint."""
        report = []
        # print(data['endpoints'])
        for endpoint, times in data['endpoints'].items():
            count = len(times)
            avg_time = round(mean(times), 4) if times else 0
            report.append([endpoint, count, avg_time])
        report.sort(key=lambda row: row[1], reverse=True)
        #report[0] -> ['/api/homeworks/...', 55312, 0.0927]
        return report

    def generate_user_agents_report(self, data):
        report = [[agent, count] for agent, count in data['user_agents'].items()]
        report.sort(key=lambda row: row[1], reverse=True)
        return report


def main():
    parser = argparse.ArgumentParser(description='Анализатор лог-файлов')
    parser.add_argument('--file', required=True, nargs='+', help='Путь к лог-файлу (можно несколько)')
    parser.add_argument('--report', required=True, choices=['average', 'user_agents'], help='Тип отчета')
    parser.add_argument('--date', help='Фильтр по дате (формат YYYY-MM-DD)')
    args = parser.parse_args()

    # Парсим дату, если указана
    date_obj = datetime.strptime(args.date, '%Y-%d-%m').date() if args.date else None

    analyzer = LogAnalyzer()
    data = analyzer.parse_logs(args.file, date_obj)
    report = analyzer.generate_report(data, args.report)

    # Определяем заголовки для таблицы
    headers = ['handler', 'total', 'avg_response_time'] if args.report == 'average' else ['user_agent', 'requests']

    # Печатаем табличку
    print(tabulate(report, headers=headers, showindex=range(len(report))))


if __name__ == '__main__':
    main()
