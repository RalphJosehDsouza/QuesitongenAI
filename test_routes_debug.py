#!/usr/bin/env python
"""Test router registration"""

import sys
sys.path.insert(0, r'c:\Users\Abcom\LLMPrototype\backend')

from fastapi import FastAPI
from app.config import settings
from app.routers import generator, analyser, evaluator

app = FastAPI(title='QuestionForge AI', version='1.0.0', docs_url='/api/docs')

print('Routes before adding routers:', len(app.routes))

app.include_router(generator.router, prefix='/api', tags=['Generator'])
app.include_router(analyser.router, prefix='/api', tags=['Analyser'])
app.include_router(evaluator.router, prefix='/api', tags=['Evaluator'])

print('Routes after adding routers:', len(app.routes))

print('\nRegistered Routes:')
for route in app.routes:
    if hasattr(route, 'path'):
        methods = getattr(route, 'methods', ['GET'])
        print(f'  {list(methods)[0]} {route.path}')
