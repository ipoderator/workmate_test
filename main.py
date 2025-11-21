#!/usr/bin/env python3
"""
Скрипт для чтения CSV файлов с данными о сотрудниках и формирования отчетов.
"""

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

try:
    from tabulate import tabulate
except ImportError:
    print(
        "Ошибка: библиотека tabulate не установлена. "
        "Установите её командой: pip install tabulate"
    )
    sys.exit(1)


def validate_file_path(file_path):
    """
    Проверяет существование и валидность файла.

    Args:
        file_path: Путь к файлу

    Raises:
        FileNotFoundError: Если файл не найден
        ValueError: Если путь не является файлом
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {file_path}")
    if not path.is_file():
        raise ValueError(f"Путь не является файлом: {file_path}")


def validate_columns(fieldnames, required_columns, file_path):
    """
    Проверяет наличие всех обязательных колонок в CSV файле.

    Args:
        fieldnames: Список колонок из CSV файла
        required_columns: Список обязательных колонок
        file_path: Путь к файлу (для сообщения об ошибке)

    Raises:
        ValueError: Если отсутствуют обязательные колонки
    """
    if fieldnames is None:
        raise ValueError(
            f"Файл {file_path} пуст или не содержит заголовков"
        )
    missing_columns = set(required_columns) - set(fieldnames)
    if missing_columns:
        missing_str = ', '.join(missing_columns)
        raise ValueError(
            f"В файле {file_path} отсутствуют обязательные "
            f"колонки: {missing_str}"
        )


def validate_row(row, file_path, row_num):
    """
    Валидирует данные строки CSV файла.

    Args:
        row: Словарь с данными строки
        file_path: Путь к файлу (для сообщения об ошибке)
        row_num: Номер строки (для сообщения об ошибке)

    Raises:
        ValueError: Если данные строки некорректны
    """
    if not row.get('position'):
        raise ValueError(
            f"В файле {file_path} на строке {row_num} "
            f"отсутствует значение position"
        )
    if not row.get('performance'):
        raise ValueError(
            f"В файле {file_path} на строке {row_num} "
            f"отсутствует значение performance"
        )
    try:
        float(row['performance'])
    except ValueError:
        raise ValueError(
            f"В файле {file_path} на строке {row_num} "
            f"некорректное значение performance: "
            f"{row['performance']}"
        )


def read_single_csv_file(file_path, required_columns):
    """
    Читает один CSV файл и возвращает список словарей с данными.

    Args:
        file_path: Путь к CSV файлу
        required_columns: Список обязательных колонок

    Returns:
        Список словарей с данными из файла

    Raises:
        ValueError: Если файл имеет некорректный формат
    """
    file_data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=',')
            validate_columns(reader.fieldnames, required_columns, file_path)

            for row_num, row in enumerate(reader, start=2):
                validate_row(row, file_path, row_num)
                file_data.append(row)
    except csv.Error as e:
        raise ValueError(
            f"Ошибка при чтении CSV файла {file_path}: {e}"
        )
    return file_data


def read_csv_files(file_paths):
    """
    Читает все CSV файлы и возвращает список словарей с данными.

    Args:
        file_paths: Список путей к CSV файлам

    Returns:
        Список словарей с данными из всех файлов

    Raises:
        FileNotFoundError: Если файл не найден
        ValueError: Если файл имеет некорректный формат или отсутствуют
            обязательные колонки
    """
    all_data = []
    required_columns = [
        'name', 'position', 'completed_tasks', 'performance',
        'skills', 'team', 'experience_years'
    ]
    for file_path in file_paths:
        validate_file_path(file_path)
        file_data = read_single_csv_file(file_path, required_columns)
        all_data.extend(file_data)
    return all_data


def generate_performance_report(data):
    """
    Генерирует отчет performance: группирует по position и вычисляет
    среднее performance.

    Args:
        data: Список словарей с данными сотрудников

    Returns:
        Список кортежей (position, average_performance), отсортированный
        по performance по убыванию
    """
    # Группируем данные по position
    position_performances = defaultdict(list)

    for row in data:
        position = row['position']
        try:
            performance = float(row['performance'])
            position_performances[position].append(performance)
        except (ValueError, KeyError):
            # Пропускаем некорректные данные
            # (должны были быть отфильтрованы при чтении)
            continue

    # Вычисляем среднее для каждой позиции
    report = []
    for position, performances in position_performances.items():
        if performances:  # Проверка на случай пустого списка
            average_performance = sum(performances) / len(performances)
            report.append((position, average_performance))

    # Сортируем по эффективности по убыванию
    report.sort(key=lambda x: x[1], reverse=True)

    return report


# Регистрация доступных отчетов
# Для добавления нового отчета нужно:
# 1. Создать функцию генерации отчета (возвращает список кортежей)
# 2. Добавить запись в словарь REPORTS с ключом (название отчета),
#    значением - словарь с ключами:
#    - 'generator': функция генерации отчета
#    - 'headers': список заголовков для таблицы
#    - 'description': описание отчета
REPORTS = {
    'performance': {
        'generator': generate_performance_report,
        'headers': ['position', 'performance'],
        'description': 'Средний performance по позициям'
    }
}


def main():
    """Основная функция для парсинга аргументов, чтения файлов и
    генерации отчета."""
    parser = argparse.ArgumentParser(
        description='Генерация отчетов по данным сотрудников из CSV файлов'
    )
    parser.add_argument(
        '--files',
        nargs='+',
        required=True,
        help='Список CSV файлов для обработки'
    )
    parser.add_argument(
        '--report',
        required=True,
        choices=list(REPORTS.keys()),
        help=(
            'Тип отчета для генерации. Доступные отчеты: '
            + ', '.join(REPORTS.keys())
        )
    )

    args = parser.parse_args()

    # Валидация аргументов
    if not args.files:
        print(
            "Ошибка: не указаны файлы для обработки",
            file=sys.stderr
        )
        sys.exit(1)

    if args.report not in REPORTS:
        print(
            f"Ошибка: неподдерживаемый тип отчета: {args.report}",
            file=sys.stderr
        )
        sys.exit(1)

    try:
        # Читаем данные из всех файлов
        data = read_csv_files(args.files)

        if not data:
            print(
                "Ошибка: не найдено данных для обработки",
                file=sys.stderr
            )
            sys.exit(1)

        # Получаем конфигурацию отчета
        report_config = REPORTS[args.report]
        generator_func = report_config['generator']
        headers = report_config['headers']

        # Генерируем отчет
        report = generator_func(data)

        if not report:
            print(
                "Ошибка: не удалось сформировать отчет",
                file=sys.stderr
            )
            sys.exit(1)

        # Формируем таблицу для вывода
        # Преобразуем кортежи в списки для tabulate и добавляем нумерацию
        table_data = [[i + 1] + list(row) for i, row in enumerate(report)]

        # Добавляем заголовок для нумерации
        headers_with_num = ['№'] + headers

        # Выводим таблицу
        print(tabulate(
            table_data,
            headers=headers_with_num,
            tablefmt='simple',
            floatfmt='.2f'
        ))

    except FileNotFoundError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Неожиданная ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
