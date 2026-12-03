# Практикум Python у LMS (пілот, JupyterLite)

Пілот вбудованого практикуму курсу Data Analyst: ноутбук 01 «Змінні й оператори»
працює прямо в браузері студента (JupyterLite + Pyodide) і вставляється в урок LMS через iFrame.
Сервер для виконання коду не потрібен: перевірка задач працює в самому ноутбуці.

- Варіант 1 (весь ноутбук): https://goitacademy.github.io/python-practicum-lite/notebooks/index.html?path=01_variables_operators.ipynb
- Варіант 2 (задача окремо): https://goitacademy.github.io/python-practicum-lite/notebooks/index.html?path=01_task_01.ipynb (і так само до `01_task_05.ipynb`)
- Варіант 3, задача окремо в простому інтерфейсі: `https://goitacademy.github.io/python-practicum-lite/practice/?nb=01&task=1` (task=1…15; дані робить build-src/make_practice.py)
- Варіант 4, усі задачі в одній рамці з перемиканням: `https://goitacademy.github.io/python-practicum-lite/practice/set.html?nb=01` (можна відкрити одразу потрібну: …set.html?nb=01#task=3)
- Усі варіанти на одній сторінці: `https://goitacademy.github.io/python-practicum-lite/variants.html`

Адреса ноутбука для iFrame:
`https://<owner>.github.io/<repo>/notebooks/index.html?path=01_variables_operators.ipynb`

## Як перезібрати

```bash
python -m venv .venv && . .venv/bin/activate
pip install jupyterlite-core==0.6.4 jupyterlite-pyodide-kernel==0.6.1 jupyter-server
# новий ноутбук з Colab: перша комірка вантажить файли не з Google Drive, а з files/
python build-src/convert.py <colab.ipynb> build-src/content/<name>.ipynb <NN>
# поруч покласти build-src/content/files/<NN>_setup.py, <NN>_key.json, grader.py
# варіант 2: по ноутбуку на задачу (тут задачі 1–5 ноутбука 01 → build-src/content/01_task_01..05.ipynb)
python build-src/split_tasks.py build-src/content/01_variables_operators.ipynb build-src/content 01 1 5
mkdir -p /tmp/lite && cd /tmp/lite && jupyter lite build --contents <repo>/build-src/content \
  --output-dir <repo>/_site --piplite-wheels <repo>/build-src/comm-0.2.3-py3-none-any.whl
```

Вміст `_site` копіюється в корінь репозиторію (поруч `.nojekyll`).

Важливо: Python (Pyodide) вантажиться з cdn.jsdelivr.net, тож у студента має відкриватися цей домен.
Розв'язки студента зберігаються лише в його браузері.
