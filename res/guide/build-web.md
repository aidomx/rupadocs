# Build Web (WASM)

Rupa dapat membangun aplikasi web client sebagai WebAssembly tanpa C
compiler. Source aplikasi hanya file Rupa; compiler menghasilkan `.wasm`,
HTML shell, dan satu bridge host generated.

## Konfigurasi `.spec`

Tambahkan `wasm: true` pada proyek dengan `target: web`:

```text
root: .
name: webwasm
target: web
wasm: true
settings: { host: "127.0.0.1", port: 8080, protocol: http }
```

Entry dicari otomatis: `app/main.rp`, lalu `main.rp`.

## Menjalankan mode dev

```sh
bin/rupa go dev
```

Perintah ini:

1. mengompilasi entry ke `dist/app.wasm` lewat backend Track B,
2. menyalin bridge `runtime/web/host.js.template` ke `dist/rupa-host.js`,
3. menulis `dist/index.html` dan `dist/manifest.json`,
4. melayani `dist/` di `http://127.0.0.1:<port>`,
5. memantau perubahan `.rp`, `.rpx`, dan `.spec`; setiap perubahan memicu
   rebuild lalu browser reload otomatis.

Buka URL tersebut di browser (Chrome/Edge 89+, Firefox 89+, Safari 15+).
Output `print` muncul di elemen `<pre id="out">`.

## Build statis

```sh
bin/rupa go build
```

Menghasilkan di `dist/`:

| File | Isi |
|---|---|
| `app.wasm` | hasil compile entry Rupa |
| `rupa-host.js` | bridge generated (WASI shim stdout/stderr, binding DOM/platform, boot WASM) |
| `index.html` | shell halaman + `<script type="module">` |
| `manifest.json` | ukuran file, build id, flag `dev`/`reload`, jumlah file JS aplikasi/generated |

Audit yang dicetak mencakup `source js files : 0` dan
`status : PASS (0% JavaScript aplikasi)`. Audit masih menghitung artefak
generated; pemindaian source JS rekursif/`--audit-js` belum ada.

## Contoh

Lihat `experiment/webwasm` di repositori:

```sh
cd experiment/webwasm
../../bin/rupa go dev
```

Source aplikasinya hanya `app/main.rp`: counter dengan satu paragraf dan
satu tombol. Semua logika dan event ditulis di Rupa.

## Builtin host (target WASM)

Backend Track B memetakan builtin berikut ke import `rupa_host.*`. Bila
program memakai salah satu builtin host, module mengimpor 28 fungsi
`rupa_host` (17 DOM + 11 platform) di samping 2 import WASI (total 30);
program WASI murni tetap hanya 2 import sehingga bisa dijalankan wasmtime
tanpa stub. Import DOM/platform belum didukung `--target wasm32-c`.

### DOM

| Builtin | Arti |
|---|---|
| `domQuery(selector)` | cari elemen, hasil handle node |
| `domCreate(tag)` | buat elemen |
| `domText(teks)` | buat text node |
| `domSetText(node, nilai)` | set `textContent` (nilai apa pun jadi teks) |
| `domSetAttr(node, nama, nilai)` | set atribut; `null` menghapus atribut |
| `domSetProp(node, nama, nilai)` | set properti DOM (`checked`, `disabled`, `value`, ...) |
| `domAppend(parent, child)` | append child |
| `domInsertBefore(parent, child, ref)` | sisipkan sebelum `ref` (`ref` null = append) |
| `domRemove(node)` | lepas node dari parent |
| `domMove(parent, node, ref)` | pindahkan node yang sudah ada |
| `domOn(node, event, fn)` | daftarkan handler; `fn` dipanggil lewat `rupa_dispatch` |
| `domOff(node, event)` | lepas listener node+event |
| `domFocus(node)` | fokus elemen |
| `domScrollIntoView(node)` | scroll elemen ke viewport |
| `domBatchBegin()` / `domBatchEnd()` | antre mutasi DOM saat batch, jalankan saat selesai |

### Platform

| Builtin | Arti |
|---|---|
| `logWrite(level, teks)` | log ke console (`0=debug 1=info 2=warn 3=error`) |
| `storageGet(key)` | baca localStorage; `null` bila tidak ada |
| `storageSet(key, nilai)` | tulis localStorage |
| `navPush(path)` / `navReplace(path)` | ubah history browser |
| `navCurrent()` | path saat ini (`pathname + search + hash`) atau `null` |
| `nowMs()` | milidetik Unix (`Date.now()`) |
| `random()` | decimal acak `0 <= x < 1` |
| `timerSet(delayMs, fn)` | jadwalkan `fn`; hasil id timer |
| `timerClear(id)` | batalkan timer |
| `queueMicrotask(fn)` | jadwalkan microtask |

Contoh counter:

```rupa
state = { n: 0 }
root = domQuery("#app")
label = domCreate("p")
domAppend(root, label)
domSetText(label, "Klik: 0")

btn = domCreate("button")
domSetText(btn, "Tambah")
domAppend(root, btn)

domOn(btn, "click", () => {
  state.n = state.n + 1
  domSetText(label, state.n)
})
```

Handler harus fungsi tanpa argumen; payload event belum diteruskan.
String hasil `storageGet`/`navCurrent` dibatasi buffer WASM 4096 byte
(dipotong bila lebih panjang).

## Batas saat ini

- Subset bahasa mengikuti backend WASM Track B: scalar, string, array/
  object dasar, kontrol alur, fungsi, closure, `print`/format string.
  Class/struct/module dan enum `color`/non-literal belum didukung dan
  gagal dengan pesan error jelas.
- `fetch`/resume async, event payload/delegation penuh, reactive WASM,
  template `.rpx`, GC mark-sweep, dan `rupa test wasm` belum ada.
- `domBatchBegin`/`domBatchEnd` mengantre mutasi DOM di bridge (belum
  memakai scheduler reactive/`requestAnimationFrame`); listener disimpan
  di `WeakMap` per node/event. Handler WASM dibatasi tabel 1024 sel.
- `domQuery`, `domCreate`, dan builtin host lain khusus target Track B;
  `--target wasm32-c` belum mendukungnya.
- `rupa go dev` memakai polling (400 ms + settle) untuk watch, bukan
  inotify; reload otomatis hanya aktif saat `hot.reload` (default true).
- Bridge memakai `fetch().arrayBuffer()` + `WebAssembly.instantiate`,
  belum `WebAssembly.instantiateStreaming`; ukuran contoh `experiment/
  webwasm` 11438 B mentah / 3201 B gzip (< 8 KB gzip).
- `wasm: true` khusus client Track B; proyek server `serve.rp` tetap
  memakai jalur SSR biasa.
- Uji otomatis host/bridge ada di `tests/wasm/host/` (`run_host.mjs`,
  `run_bridge.mjs`) memakai mock Node + DOM palsu; uji browser nyata
  (Chrome/Firefox/Safari) belum dilakukan di mesin ini.
