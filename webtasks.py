#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Asenkron JavaScript Çalıştırıcı

QtWebEngine 5.x'te runJavaScript() Promise sonuçlarını beklemez. Aygaz sitesindeki
konum seçici (react-select) menüleri asenkron render edildiği için işlemler
`async` fonksiyon olarak sayfada başlatılır, sonuç window.__aygazTasks içine
yazılır ve Python tarafı sonucu belirli aralıklarla yoklar.
"""

import itertools

from PyQt5.QtCore import QTimer

_task_counter = itertools.count(1)


def _wrap(task_id: str, body: str) -> str:
    return f"""
    (function() {{
        window.__aygazTasks = window.__aygazTasks || {{}};
        window.__aygazTasks['{task_id}'] = {{done: false}};
        (async () => {{
            {body}
        }})().then(
            (r) => {{ window.__aygazTasks['{task_id}'] = {{done: true, result: r}}; }},
            (e) => {{ window.__aygazTasks['{task_id}'] = {{done: true, result: {{success: false, error: String((e && e.message) || e)}}}}; }}
        );
        return true;
    }})();
    """


def _poll(task_id: str) -> str:
    return f"""
    (function() {{
        var tasks = window.__aygazTasks || {{}};
        var t = tasks['{task_id}'];
        if (t && t.done) {{ delete tasks['{task_id}']; return t; }}
        return t ? {{done: false}} : {{done: false, missing: true}};
    }})();
    """


def run_async_js(page, body: str, callback, timeout_ms: int = 20000, interval_ms: int = 300):
    """
    `body`, bir async fonksiyonun gövdesidir (await kullanabilir, return ile sonuç döner).
    Sonuç (veya zaman aşımında {'success': False, 'error': ...}) callback'e verilir.
    Sayfa bu sırada yeniden yüklenirse görev kaybolur ve zaman aşımı ile sonuçlanır.
    """
    task_id = f"t{next(_task_counter)}"
    state = {'elapsed': 0, 'finished': False}
    timer = QTimer(page)

    def finish(result):
        if state['finished']:
            return
        state['finished'] = True
        timer.stop()
        timer.deleteLater()
        callback(result)

    def on_poll_result(res):
        if state['finished']:
            return
        if isinstance(res, dict) and res.get('done'):
            finish(res.get('result'))
        elif state['elapsed'] >= timeout_ms:
            finish({'success': False, 'error': f'Zaman aşımı ({timeout_ms // 1000} sn)'})

    def poll():
        state['elapsed'] += interval_ms
        page.runJavaScript(_poll(task_id), on_poll_result)

    timer.timeout.connect(poll)
    page.runJavaScript(_wrap(task_id, body))
    timer.start(interval_ms)
    return task_id
