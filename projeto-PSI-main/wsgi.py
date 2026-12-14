# Ponto de entrada do Apache (mod_wsgi). O Apache procura a variável "application".
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app as application
