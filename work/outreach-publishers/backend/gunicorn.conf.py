"""Gunicorn config: strip query string from access log so ?k=<token> never lands in Fly logs."""
import os

workers = 2
bind = f"0.0.0.0:{os.getenv('PORT', '8080')}"
accesslog = "-"
errorlog = "-"
# %(U)s = path without query string (vs %(r)s which includes it).
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(m)s %(U)s %(H)s" %(s)s %(b)s "%(f)s" "%(a)s"'
