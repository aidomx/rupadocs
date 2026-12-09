root: .
name: rupadocs
author: aidomx
version: "1.0"

target: web
arch: unknown
debug: true
release: false

settings: { host: "127.0.0.1", port: 5173 }

# Dokumentasi ditulis sebagai markdown di res/ — dirender modul markdown.
view.engine: markdown

hot.reload: true
hot.list: [
  "app",
  "serve.rp",
  "res",
  "styles",
]
