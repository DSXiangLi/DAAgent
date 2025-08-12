# -*- coding: utf-8 -*-
from typing import List, Dict, Any

def update_notebook_data(cell_list: List[dict]) -> Dict:
    header_message = """<p style="text-align:center;">Data Analysis Agent</p>"""

    notebook = {
        "metadata": {
            "kernel_info": {"name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
        "nbformat": 4,
        "nbformat_minor": 0,
        "cells": [{"cell_type": "markdown", "metadata": {}, "source": header_message}]
    }

    for cell in cell_list:
        notebook['cells'].append(cell)
    return notebook


def parse_nb(execution: Any) -> List[Dict]:
    outputs = []

    if execution.logs.stdout:
        outputs.append({
            'output_type': 'stream',
            'name': 'stdout',
            'text': ''.join(execution.logs.stdout)
        })

    if execution.logs.stderr:
        outputs.append({
            'output_type': 'stream',
            'name': 'stderr',
            'text': ''.join(execution.logs.stderr)
        })

    if execution.error:
        outputs.append({
            'output_type': 'error',
            'ename': execution.error.name,
            'evalue': execution.error.value,
            'traceback': list(filter(None, execution.error.traceback.split('\n')))
        })

    # 因为matplotlib如果保存图片则会被e2b检测到两张图片
    for result in execution.results:
        output = {
            'output_type': 'execute_result' if result.is_main_result else 'display_data',
            'metadata': {},
            'data': {}
        }

        if result.text: output['data']['text/plain'] = result.text
        if result.html: output['data']['text/html'] = result.html
        if result.png: output['data']['image/png'] = result.png
        if result.svg: output['data']['image/svg+xml'] = result.svg
        if result.jpeg: output['data']['image/jpeg'] = result.jpeg
        if result.pdf: output['data']['application/pdf'] = result.pdf
        if result.latex: output['data']['text/latex'] = result.latex
        if result.json: output['data']['application/json'] = result.json
        if result.javascript: output['data']['application/javascript'] = result.javascript

        if result.is_main_result and execution.execution_count is not None:
            output['execution_count'] = execution.execution_count

        # 只有当data不为空时才添加output
        if output['data']:
            outputs.append(output)
    return outputs
