#!/bin/bash

echo "════════════════════════════════════════════════════════"
echo "  АВТОМАТИЧЕСКОЕ РАЗВЁРТЫВАНИЕ СИСТЕМЫ СТОЛОВОЙ"
echo "════════════════════════════════════════════════════════"
echo ""

# Проверка наличия Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 не найден. Установите Python 3.8+!"
    exit 1
fi

echo "✓ Python найден: $(python3 --version)"
echo ""

# Установка зависимостей
echo "📦 Установка зависимостей..."
if pip install -r requirements.txt 2>&1 | grep -q "externally-managed"; then
    echo "⚠️  Обнаружена защищённая система Python (Arch/Fedora)"
    echo "📌 Создание виртуального окружения..."
    python3 -m venv venv
    
    # Активация в зависимости от оболочки
    if [ -n "$BASH_VERSION" ]; then
        source venv/bin/activate
    elif [ -n "$ZSH_VERSION" ]; then
        source venv/bin/activate
    else
        # Fish shell
        source venv/bin/activate.fish 2>/dev/null || source venv/bin/activate
    fi
    
    echo "✓ Виртуальное окружение активировано"
    pip install -r requirements.txt
else
    echo "✓ Зависимости установлены"
fi

echo ""

# Удаление старых миграций и БД
echo "🗑️  Очистка старых данных..."
rm -f db.sqlite3
rm -f */migrations/0*.py

echo "✓ Старые данные удалены"
echo ""

# Создание миграций
echo "🔨 Создание миграций..."
python3 manage.py makemigrations core users
python3 manage.py makemigrations

if [ $? -ne 0 ]; then
    echo "❌ Ошибка при создании миграций!"
    exit 1
fi

echo "✓ Миграции созданы"
echo ""

# Применение миграций
echo "🗄️  Применение миграций к базе данных..."
python3 manage.py migrate

if [ $? -ne 0 ]; then
    echo "❌ Ошибка при применении миграций!"
    exit 1
fi

echo "✓ База данных создана"
echo ""

# Заполнение тестовыми данными
echo "🎲 Заполнение тестовыми данными..."
python3 manage.py populate_test_data

if [ $? -ne 0 ]; then
    echo "❌ Ошибка при заполнении данными!"
    exit 1
fi

echo "✓ Тестовые данные загружены"
echo ""

# Финальное сообщение
echo "════════════════════════════════════════════════════════"
echo "  ✅ РАЗВЁРТЫВАНИЕ ЗАВЕРШЕНО УСПЕШНО!"
echo "════════════════════════════════════════════════════════"
echo ""
echo "📝 Тестовые пользователи:"
echo "   Администратор: admin / admin123"
echo "   Повар:         cook / cook123"
echo "   Студенты:      student1-5 / student123"
echo ""
echo "🚀 Запуск сервера:"
echo "   python3 manage.py runserver"
echo ""
echo "🌐 Откройте в браузере:"
echo "   http://127.0.0.1:8000/"
echo ""
echo "════════════════════════════════════════════════════════"
