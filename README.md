# Сравнение LRU, LFU и ARC при кэшировании ответов языковых моделей

Рябчук Павел Андреевич, группа ДЭ 18-25. Алгоритмизация и программирование.

[Открыть симулятор](https://cache--studlab26.sourcecraft.site/) · [Пример с кодом](https://cache--studlab26.sourcecraft.site/example.html)

## Материалы

- [Курсовой проект в Word](docs/coursework.docx) и [PDF для печати](docs/coursework.pdf)
- [Презентация PowerPoint](docs/slides.pptx) и [слайды PDF](docs/slides.pdf)
- [Исходный текст XeLaTeX](latex/main.tex) и [класс оформления](latex/timcw.cls)
- [Реализация алгоритмов](program/cache.py) и [контрольная последовательность](program/data/control.csv)

## Как запустить

После распаковки откройте index.html в браузере. Страница работает без сети. Синтетические ключи обозначают запросы, а сохранённые значения заменяют ответы внешней модели. Ключи доступа не требуются.

Для запуска из корня проекта в Python 3.12 достаточно стандартной библиотеки.

~~~shell
cd program
python main.py data/control.csv -c 3
python -m unittest -v
~~~

На 12 обращениях LRU даёт 5 попаданий, LFU и ARC дают по 6. При четырёх местах у всех трёх по 8. Сценарий experiment.py заново формирует потоки и пересчитывает 240 серий, затем phases.py разбирает две части потока shift. Скрипт plot_results.py требует установки пакетов из requirements-plots.txt. Дополнительная проверка в Node.js выполняется командой node test_browser.cjs.

## Сборка текста

Откройте каталог latex и дважды выполните команду xelatex main.tex. Для сборки подходят также Tectonic и команда tectonic main.tex. Используются системные шрифты Times New Roman и Courier New либо Liberation Serif и Liberation Mono. Дистрибутив TeX при первом запуске может загрузить недостающие пакеты из сети. Печатный PDF получен из Word, поэтому разбивка на страницы при сборке в XeLaTeX может отличаться.

Оформление основано на [шаблоне В. А. Калитвина](https://github.com/kalitvin/tim_coursework_template). В классе уточнены шрифты и реквизиты титульного листа. Исходные данные синтетические. Описание источников и ограничений приведено в работе.
