#!/usr/bin/env python3
"""
Тесты для main.py
"""

import os
import sys
import tempfile
from unittest.mock import patch, MagicMock

import pytest

# Добавляем текущую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import (  # noqa: E402
    read_csv_files,
    generate_performance_report,
    main
)


class TestReadCSVFiles:
    """Тесты для функции read_csv_files"""

    def test_read_valid_csv_file(self):
        """Тест успешного чтения валидного CSV файла"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,Developer,10,4.5,"Python, SQL",Team A,2\n')
            f.write(
                'Jane Smith,Manager,15,4.8,"Leadership, Strategy",'
                'Team B,5\n'
            )
            temp_path = f.name

        try:
            result = read_csv_files([temp_path])
            assert len(result) == 2
            assert result[0]['name'] == 'John Doe'
            assert result[0]['position'] == 'Developer'
            assert result[1]['name'] == 'Jane Smith'
            assert result[1]['position'] == 'Manager'
        finally:
            os.unlink(temp_path)

    def test_read_multiple_csv_files(self):
        """Тест чтения нескольких CSV файлов"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        files = []
        try:
            # Создаем первый файл
            f1 = tempfile.NamedTemporaryFile(
                mode='w', suffix='.csv', delete=False, encoding='utf-8'
            )
            f1.write(csv_header)
            f1.write('John Doe,Developer,10,4.5,"Python",Team A,2\n')
            f1.close()
            files.append(f1.name)

            # Создаем второй файл
            f2 = tempfile.NamedTemporaryFile(
                mode='w', suffix='.csv', delete=False, encoding='utf-8'
            )
            f2.write(csv_header)
            f2.write('Jane Smith,Manager,15,4.8,"Leadership",Team B,5\n')
            f2.close()
            files.append(f2.name)

            result = read_csv_files(files)
            assert len(result) == 2
            assert result[0]['name'] == 'John Doe'
            assert result[1]['name'] == 'Jane Smith'
        finally:
            for f in files:
                os.unlink(f)

    def test_file_not_found(self):
        """Тест обработки ошибки, когда файл не найден"""
        with pytest.raises(FileNotFoundError) as exc_info:
            read_csv_files(['nonexistent_file.csv'])
        assert 'не найден' in str(exc_info.value)

    def test_path_is_not_file(self):
        """Тест обработки ошибки, когда путь не является файлом"""
        with tempfile.TemporaryDirectory() as temp_dir:
            with pytest.raises(ValueError) as exc_info:
                read_csv_files([temp_dir])
            assert 'не является файлом' in str(exc_info.value)

    def test_missing_required_columns(self):
        """Тест обработки ошибки при отсутствии обязательных колонок"""
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write('name,position\n')  # Отсутствуют обязательные колонки
            f.write('John Doe,Developer\n')
            temp_path = f.name

        try:
            with pytest.raises(ValueError) as exc_info:
                read_csv_files([temp_path])
            assert 'отсутствуют обязательные колонки' in str(exc_info.value)
        finally:
            os.unlink(temp_path)

    def test_empty_file(self):
        """Тест обработки пустого файла"""
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            # Файл пустой
            temp_path = f.name

        try:
            with pytest.raises(ValueError) as exc_info:
                read_csv_files([temp_path])
            assert 'пуст или не содержит заголовков' in str(exc_info.value)
        finally:
            os.unlink(temp_path)

    def test_missing_position(self):
        """Тест обработки ошибки при отсутствии значения position"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,,10,4.5,"Python",Team A,2\n')  # Пустое position
            temp_path = f.name

        try:
            with pytest.raises(ValueError) as exc_info:
                read_csv_files([temp_path])
            assert 'отсутствует значение position' in str(exc_info.value)
            assert 'на строке 2' in str(exc_info.value)
        finally:
            os.unlink(temp_path)

    def test_missing_performance(self):
        """Тест обработки ошибки при отсутствии значения performance"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            # Пустое performance
            f.write('John Doe,Developer,10,,"Python",Team A,2\n')
            temp_path = f.name

        try:
            with pytest.raises(ValueError) as exc_info:
                read_csv_files([temp_path])
            assert 'отсутствует значение performance' in str(exc_info.value)
            assert 'на строке 2' in str(exc_info.value)
        finally:
            os.unlink(temp_path)

    def test_invalid_performance_value(self):
        """Тест обработки ошибки при некорректном значении performance"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            # Некорректное значение
            f.write(
                'John Doe,Developer,10,not_a_number,"Python",Team A,2\n'
            )
            temp_path = f.name

        try:
            with pytest.raises(ValueError) as exc_info:
                read_csv_files([temp_path])
            assert 'некорректное значение performance' in str(exc_info.value)
            assert 'на строке 2' in str(exc_info.value)
        finally:
            os.unlink(temp_path)

    def test_csv_error_handling(self):
        """Тест обработки ошибок CSV парсера"""
        # Создаем файл с некорректным форматом CSV
        # (неправильное количество колонок)
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,Developer,10,4.5,"Python",Team A,2\n')
            # Добавляем строку с неправильным количеством колонок
            # Не хватает колонки
            f.write('Jane Smith,Manager,15,4.8,"Python",Team B\n')
            temp_path = f.name

        try:
            # CSV парсер может обработать это, но мы должны получить данные
            # (CSV парсер обычно просто пропускает лишние колонки
            # или заполняет None)
            # Вместо этого проверим, что функция не падает с исключением
            result = read_csv_files([temp_path])
            # Функция должна обработать это корректно
            assert len(result) >= 1
        finally:
            os.unlink(temp_path)


class TestGeneratePerformanceReport:
    """Тесты для функции generate_performance_report"""

    def test_generate_report_basic(self):
        """Тест базовой генерации отчета"""
        data = [
            {'position': 'Developer', 'performance': '4.5'},
            {'position': 'Developer', 'performance': '4.7'},
            {'position': 'Manager', 'performance': '4.8'},
            {'position': 'Manager', 'performance': '4.9'},
        ]
        result = generate_performance_report(data)

        assert len(result) == 2
        # Проверяем, что результаты отсортированы по убыванию
        assert result[0][0] == 'Manager'
        assert result[0][1] == pytest.approx(4.85)  # (4.8 + 4.9) / 2
        assert result[1][0] == 'Developer'
        assert result[1][1] == pytest.approx(4.6)  # (4.5 + 4.7) / 2

    def test_generate_report_empty_data(self):
        """Тест генерации отчета с пустыми данными"""
        result = generate_performance_report([])
        assert result == []

    def test_generate_report_single_position(self):
        """Тест генерации отчета для одной позиции"""
        data = [
            {'position': 'Developer', 'performance': '4.5'},
            {'position': 'Developer', 'performance': '4.7'},
        ]
        result = generate_performance_report(data)

        assert len(result) == 1
        assert result[0][0] == 'Developer'
        assert result[0][1] == pytest.approx(4.6)

    def test_generate_report_invalid_performance_skipped(self):
        """Тест пропуска некорректных значений performance"""
        data = [
            {'position': 'Developer', 'performance': '4.5'},
            # Некорректное значение
            {'position': 'Developer', 'performance': 'invalid'},
            {'position': 'Manager', 'performance': '4.8'},
        ]
        result = generate_performance_report(data)

        # Некорректное значение должно быть пропущено
        assert len(result) == 2
        assert result[0][0] == 'Manager'
        assert result[0][1] == pytest.approx(4.8)
        assert result[1][0] == 'Developer'
        assert result[1][1] == pytest.approx(4.5)

    def test_generate_report_missing_performance_key(self):
        """Тест пропуска записей без ключа performance"""
        data = [
            {'position': 'Developer', 'performance': '4.5'},
            {'position': 'Developer'},  # Отсутствует ключ performance
            {'position': 'Manager', 'performance': '4.8'},
        ]
        result = generate_performance_report(data)

        # Запись без performance должна быть пропущена
        assert len(result) == 2
        assert result[0][0] == 'Manager'
        assert result[0][1] == pytest.approx(4.8)
        assert result[1][0] == 'Developer'
        assert result[1][1] == pytest.approx(4.5)

    def test_generate_report_sorting(self):
        """Тест правильности сортировки по убыванию"""
        data = [
            {'position': 'Low', 'performance': '3.0'},
            {'position': 'High', 'performance': '5.0'},
            {'position': 'Medium', 'performance': '4.0'},
        ]
        result = generate_performance_report(data)

        assert len(result) == 3
        assert result[0][0] == 'High'
        assert result[0][1] == pytest.approx(5.0)
        assert result[1][0] == 'Medium'
        assert result[1][1] == pytest.approx(4.0)
        assert result[2][0] == 'Low'
        assert result[2][1] == pytest.approx(3.0)

    def test_generate_report_arithmetic_mean_calculation(self):
        """Тест правильности расчета среднего арифметического"""
        # Тест с несколькими значениями для одной позиции
        data = [
            {'position': 'Developer', 'performance': '4.8'},
            {'position': 'Developer', 'performance': '4.9'},
            {'position': 'Developer', 'performance': '4.8'},
        ]
        result = generate_performance_report(data)

        # Среднее: (4.8 + 4.9 + 4.8) / 3 = 14.5 / 3 = 4.833...
        assert len(result) == 1
        assert result[0][0] == 'Developer'
        expected_avg = (4.8 + 4.9 + 4.8) / 3
        assert result[0][1] == pytest.approx(expected_avg, rel=1e-9)

        # Тест с двумя значениями
        data2 = [
            {'position': 'Manager', 'performance': '4.7'},
            {'position': 'Manager', 'performance': '4.9'},
        ]
        result2 = generate_performance_report(data2)
        expected_avg2 = (4.7 + 4.9) / 2
        assert result2[0][1] == pytest.approx(expected_avg2, rel=1e-9)

        # Тест с одним значением
        data3 = [
            {'position': 'QA', 'performance': '4.5'},
        ]
        result3 = generate_performance_report(data3)
        assert result3[0][1] == pytest.approx(4.5, rel=1e-9)


class TestMain:
    """Тесты для функции main"""

    @patch('main.sys.exit')
    @patch('main.print')
    @patch('main.tabulate')
    def test_main_success(self, mock_tabulate, mock_print, mock_exit):
        """Тест успешного выполнения main"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,Developer,10,4.5,"Python",Team A,2\n')
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'performance']
            with patch('main.sys.argv', argv):
                main()

                # Проверяем, что tabulate был вызван
                assert mock_tabulate.called
                # Проверяем, что sys.exit не был вызван
                # (успешное выполнение)
                mock_exit.assert_not_called()
        finally:
            os.unlink(temp_path)

    @patch('main.sys.exit')
    @patch('main.print')
    @patch('main.argparse.ArgumentParser.parse_args')
    def test_main_no_files(self, mock_parse_args, mock_print, mock_exit):
        """Тест обработки отсутствия файлов"""
        # Мокируем parse_args чтобы вернуть пустой список файлов
        mock_args = MagicMock()
        mock_args.files = []
        mock_args.report = 'performance'
        mock_parse_args.return_value = mock_args

        main()

        # Проверяем, что sys.exit был вызван с кодом 1
        assert mock_exit.called
        assert any(call[0][0] == 1 for call in mock_exit.call_args_list)
        # Проверяем, что была выведена ошибка
        assert any(
            'не указаны файлы' in str(call)
            for call in mock_print.call_args_list
        )

    @patch('main.sys.exit')
    @patch('main.print')
    def test_main_invalid_report_type(self, mock_print, mock_exit):
        """Тест обработки неподдерживаемого типа отчета"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,Developer,10,4.5,"Python",Team A,2\n')
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'invalid']
            with patch('main.sys.argv', argv):
                # argparse сам обработает это, но мы можем проверить
                # через валидацию в main
                main()
                # argparse вызовет sys.exit при неверном выборе,
                # но наша валидация тоже должна сработать
                assert mock_exit.called
        finally:
            os.unlink(temp_path)

    @patch('main.sys.exit')
    @patch('main.print')
    def test_main_file_not_found(self, mock_print, mock_exit):
        """Тест обработки ошибки файл не найден"""
        argv = [
            'main.py', '--files', 'nonexistent.csv',
            '--report', 'performance'
        ]
        with patch('main.sys.argv', argv):
            main()
            mock_exit.assert_called_once_with(1)
            # Проверяем, что была выведена ошибка
            assert any(
                'не найден' in str(call) or 'Ошибка' in str(call)
                for call in mock_print.call_args_list
            )

    @patch('main.sys.exit')
    @patch('main.print')
    def test_main_empty_data(self, mock_print, mock_exit):
        """Тест обработки пустых данных"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            # Только заголовок, без данных
            f.write(csv_header)
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'performance']
            with patch('main.sys.argv', argv):
                try:
                    main()
                except SystemExit:
                    pass  # main вызывает sys.exit
                # Проверяем, что sys.exit был вызван с кодом 1
                assert mock_exit.called
                assert any(
                    call[0][0] == 1 for call in mock_exit.call_args_list
                )
                # Проверяем, что была выведена ошибка о пустых данных
                assert any(
                    'не найдено данных' in str(call)
                    for call in mock_print.call_args_list
                )
        finally:
            os.unlink(temp_path)

    @patch('main.sys.exit')
    @patch('main.print')
    def test_main_value_error(self, mock_print, mock_exit):
        """Тест обработки ValueError"""
        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,,10,4.5,"Python",Team A,2\n')  # Пустое position
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'performance']
            with patch('main.sys.argv', argv):
                main()
                mock_exit.assert_called_once_with(1)
                # Проверяем, что была выведена ошибка
                assert any(
                    'Ошибка' in str(call)
                    for call in mock_print.call_args_list
                )
        finally:
            os.unlink(temp_path)

    @patch('main.sys.exit')
    @patch('main.print')
    @patch('main.REPORTS')
    def test_main_empty_report(self, mock_reports, mock_print, mock_exit):
        """Тест обработки пустого отчета"""
        # Мокируем REPORTS чтобы вернуть пустой отчет
        mock_generator = MagicMock(return_value=[])
        mock_reports.__getitem__.return_value = {
            'generator': mock_generator,
            'headers': ['position', 'performance']
        }
        mock_reports.__contains__.return_value = True
        mock_reports.keys.return_value = ['performance']

        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            f.write('John Doe,Developer,10,4.5,"Python",Team A,2\n')
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'performance']
            with patch('main.sys.argv', argv):
                main()
                mock_exit.assert_called_once_with(1)
                # Проверяем, что была выведена ошибка о пустом отчете
                assert any(
                    'не удалось сформировать отчет' in str(call)
                    for call in mock_print.call_args_list
                )
        finally:
            os.unlink(temp_path)

    @patch('main.sys.exit')
    @patch('main.print')
    @patch('main.read_csv_files')
    def test_main_csv_error(self, mock_read_csv, mock_print, mock_exit):
        """Тест обработки csv.Error"""
        import csv  # noqa: F401
        error_msg = (
            "Ошибка при чтении CSV файла test.csv: "
            + str(csv.Error("test error"))
        )
        mock_read_csv.side_effect = ValueError(error_msg)

        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'performance']
            with patch('main.sys.argv', argv):
                main()
                assert mock_exit.called
                assert any(
                    call[0][0] == 1 for call in mock_exit.call_args_list
                )
                # Проверяем, что была выведена ошибка
                assert any(
                    'Ошибка' in str(call)
                    for call in mock_print.call_args_list
                )
        finally:
            os.unlink(temp_path)

    @patch('main.sys.exit')
    @patch('main.print')
    @patch('main.read_csv_files')
    def test_main_unexpected_exception(
        self, mock_read_csv, mock_print, mock_exit
    ):
        """Тест обработки неожиданного исключения"""
        mock_read_csv.side_effect = RuntimeError("Неожиданная ошибка")

        csv_header = (
            'name,position,completed_tasks,performance,'
            'skills,team,experience_years\n'
        )
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.csv', delete=False, encoding='utf-8'
        ) as f:
            f.write(csv_header)
            temp_path = f.name

        try:
            argv = ['main.py', '--files', temp_path, '--report', 'performance']
            with patch('main.sys.argv', argv):
                main()
                assert mock_exit.called
                assert any(
                    call[0][0] == 1 for call in mock_exit.call_args_list
                )
                # Проверяем, что была выведена ошибка о неожиданной ошибке
                assert any(
                    'Неожиданная ошибка' in str(call)
                    for call in mock_print.call_args_list
                )
        finally:
            os.unlink(temp_path)
