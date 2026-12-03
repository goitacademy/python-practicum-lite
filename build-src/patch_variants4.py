s = open('variants.html', encoding='utf-8').read()
if 'Варіант 4' not in s:
    s = s.replace("<h1>Практикум Python у LMS: три варіанти</h1>", "<h1>Практикум Python у LMS: чотири варіанти</h1>")
    sec = ('<h2>Варіант 4. Усі задачі в одній рамці, з перемиканням</h2>\n'
           '<p>Той самий простий інтерфейс, що у варіанті 3, але в одній рамці: зверху номери задач, унизу «Попередня» і «Наступна». Розв\'язані задачі позначаються ✓, код кожної задачі зберігається окремо.</p>\n'
           '<iframe src="practice/set.html?nb=01" height="760" loading="lazy" title="Задачі 1–5"></iframe>\n'
           '<p class="n">Адреса: <code>https://goitacademy.github.io/python-practicum-lite/practice/set.html?nb=01</code></p>\n')
    i = s.rindex('</body>')
    s = s[:i] + sec + '\n' + s[i:]
    open('variants.html', 'w', encoding='utf-8').write(s)
print('ok' if 'Варіант 4' in s else 'FAIL')
