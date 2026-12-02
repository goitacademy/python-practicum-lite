s = open('variants.html', encoding='utf-8').read()
s = s.replace("<h1>Практикум Python у LMS: два варіанти</h1>", "<h1>Практикум Python у LMS: три варіанти</h1>")
sec = ('<h2>Варіант 3. Задача окремою рамкою, простий інтерфейс</h2>\n'
       '<p>Без інтерфейсу Jupyter: умова, редактор коду і кнопка «Перевірити». Дані задачі підвантажуються самі, окремо нічого запускати не треба. Код студента зберігається в його браузері. Нижче задачі 1–5.</p>\n')
for n in range(1, 6):
    sec += (f'<h3>Завдання {n}</h3>\n'
            f'<iframe src="practice/?nb=01&amp;task={n}" height="640" loading="lazy" title="Завдання {n}"></iframe>\n'
            f'<p class="n">Адреса: <code>https://goitacademy.github.io/python-practicum-lite/practice/?nb=01&amp;task={n}</code></p>\n')
i = s.rindex('</body>')
s = s[:i] + sec + '\n' + s[i:]
open('variants.html', 'w', encoding='utf-8').write(s)
print('ok' if 'Варіант 3' in s else 'FAIL')
