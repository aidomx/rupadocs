# 0% JavaScript

Rupa menargetkan aplikasi web **tanpa JavaScript aplikasi**. Browser hanya
mengekspos DOM lewat JavaScript, jadi target ini dibagi menjadi tiga level.

## Level A — 0% JavaScript aplikasi (target v1)

- Tidak ada file `.js`/`.mjs`/`.cjs` di source aplikasi.
- Tidak ada `npm`, `package.json`, bundler, atau framework JS.
- Semua state, view, event, dan router ditulis dalam Rupa.
- Build boleh menghasilkan **satu** bridge host, `dist/rupa-host.js`.
  Bridge hanya berisi:
  - `WebAssembly.instantiateStreaming`,
  - binding DOM (`dom_create`, `dom_set_text`, `dom_add_event`, ...),
  - `fetch`, timer, storage, History API, log,
  - dispatch event dari host ke export WASM.
- Bridge adalah artefak generated, bukan kode aplikasi. Budget: **< 8 KB
  gzip**, tanpa dependensi.

## Level B — 0 byte JavaScript (riset)

Tidak ada satu byte pun JavaScript, termasuk bridge. Di browser standar
saat ini ini belum mungkin. Jalur riset:

1. Rupa Shell / WebView native dengan host DOM sendiri (bukan browser
   standar).
2. WebAssembly DOM/Web IDL bindings atau browser yang menyediakan host
   import DOM tanpa JS.
3. Renderer non-DOM (WebGPU/Canvas) dengan host native.

Level B tidak menjadi blocker v1.

## Level C — 0 JS termasuk tooling

Dev server, test runner, dan browser E2E boleh memakai alat bantu selama
tidak ikut dikirim ke aplikasi.

## Audit

Flag `rupa go build --audit-js` belum diimplementasi; saat ini
`rupa go build` mencetak ringkasan audit statis dan menulis field
`source_js`/`generated_js` ke `manifest.json`:

```text
audit: source js files : 0
audit: generated bridge: rupa-host.js
audit: status : PASS (0% JavaScript aplikasi)
```

Aturan audit yang dituju (pemindaian rekursif belum ada):

- Gagal bila ada `.js`/`.mjs`/`.cjs` di source aplikasi.
- Gagal bila bridge melebihi budget.
- Gagal bila output berisi lebih dari satu file JS generated.
- Bridge tidak boleh memuat logika aplikasi (hanya binding host).

## Status

- Definisi Level A/B/C: terkunci (Fase 0).
- Backend WASM (Track B/Track A): subset inti sudah berjalan (lihat
  [WebAssembly](webassembly.md)).
- Bridge generated (`runtime/web/host.js.template` -> `dist/rupa-host.js`)
  sudah memuat shim WASI + binding `rupa_host` DOM/platform, dispatch event
  `rupa_dispatch`, boot, dan polling reload. Contoh counter
  `experiment/webwasm` sudah ter-build/ter-serve dan diuji lewat Node +
  fake DOM (`tests/wasm/host/`); browser nyata belum diuji di mesin ini.
  Bridge contoh 11438 B mentah / 3201 B gzip (< 8 KB gzip).
- Audit rekursif/`--audit-js`, `fetch`/async, reactive WASM, dan template
  `.rpx` belum ada. Lihat `todos/5_12_2026.md`.
