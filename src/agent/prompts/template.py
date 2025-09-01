# -*- coding: utf-8 -*-
import os
from jinja2 import Environment, FileSystemLoader, select_autoescape
from datetime import datetime


def get_current_date():
    today = datetime.today().strftime('%Y-%m-%d')
    return today


env = Environment(
    loader=FileSystemLoader(os.path.dirname(__file__)),
    autoescape=select_autoescape(),
    trim_blocks=True,
    lstrip_blocks=True,
)


def get_prompt_template(name, input_vars=None) -> str:
    try:
        template = env.get_template(f"{name}.md")
        if input_vars:
            input_vars['current_date'] = get_current_date()
        else:
            input_vars = {}
        system_prompt = template.render(**input_vars)
        return system_prompt
    except Exception as e:
        raise ValueError(f"Error loading template {name}: {e}")
