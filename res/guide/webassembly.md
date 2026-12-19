# WebAssembly

Rupa dapat dikompilasi ke WebAssembly (`.wasm`) untuk dijalankan di
wasmtime/Node WASI atau browser. Backend WASM memakai IR yang sama dengan
interpreter dan backend C.

## Perintah

```bash
# Track B: encoder WASM sendiri, tanpa C compiler
rupa app.rp --target wasm32 -o app.wasm

# Track A: C standalone + clang --target=wasm32-wasi (bootstrap)
rupa app.rp --target wasm32-c -o app.wasm

# jalankan di wasmtime
wasmtime run app.wasm
```

Track B tidak membutuhkan `clang`. Track A membutuhkan `clang`, `lld-19`,
`libclang-rt-19-dev-wasm32`, dan `wasi-libc`.

## Model eksekusi

```text
source .rp -> lexer/parser -> AST -> IR
  -> backend WASM -> app.wasm -> wasmtime / browser bridge
```

- **Track B** (`--target wasm32`): IR subset ditulis langsung ke biner
  WASM oleh encoder sendiri (LEB128, section type/import/function/table/
  memory/export/code/data).
- **Track A** (`--target wasm32-c`): IR subset ditulis ke C standalone
  (runtime kecil, tanpa librupa), lalu dikompilasi dengan
  `clang --target=wasm32-wasi`.

Kedua track harus berperilaku sama dengan interpreter. Perbedaan perilaku
dianggap bug.

## Memori

- Linear memory 32-bit, tumbuh per halaman 64 KiB. Pointer adalah offset
  `u32` ke linear memory.
- Semua buffer yang menyeberang ke host berbentuk `(ptr, len)` UTF-8 dan
  host wajib menyalin sebelum kembali.
- Tidak ada moving GC di v1 agar pointer/handle host tetap stabil.
- **Track B**: nilai disimpan sebagai sel 16 byte
  `{tag i32, len i32, payload i64}`. Tag: 0 null, 1 number (i64),
  2 boolean, 3 string (ptr + panjang), 4 array, 5 object, 6 decimal
  (bit f64 di payload), 7 closure (`(envPtr << 32) | tableIndex`).
  Frame fungsi tinggal di shadow stack; string/array/object dinamis di
  bump heap; konstanta di data segment.
- **Track A**: memakai `struct Val { tag, num, str, ptr, double dec }`.

## Nilai dan fitur yang didukung

`null`, number, decimal, boolean, string, array, object, variabel +
`const`, aritmetika `+ - * / %` dan unary `-`, perbandingan, logika,
`if`/loop/branch, fungsi + rekursi, member/index, `print`/`println`
dengan format string `%s/%d/%i/%u/%x/%X/%o/%f/%F/%e/%E/%g/%G/%c/%%`,
`check` tipe scalar, binding loop `for`/`rev`, enum konstan, top-level
global lintas fungsi, dan closure tanpa/dengan capture (`IR_INTERP` +
indirect call).

Fitur di luar subset (class/struct/module, enum `color`/non-literal,
`IR_REALLOC`/`IR_FREE`/`IR_STRSLOT_*`) ditolak dengan pesan error yang
menyebut opcode dan fungsi, tanpa menulis file output.

## Host ABI

Kontrak ada di `include/runtime/wasm/host.h`; detail lengkap per import
ada di `maps/host-abi.md` dan panduan [Build Web](build-web.md).

### Export

| Export | Signature | Keterangan |
|---|---|---|
| `_start` | `() -> ()` | entry WASI |
| `rupa_start` | `() -> i32` | entry aplikasi |
| `rupa_alloc` | `(size i32) -> ptr i32` | alokasi untuk host |
| `rupa_free` | `(ptr i32)` | free (stub) |
| `rupa_gc` | `()` | trigger GC manual (stub) |
| `rupa_dispatch` | `(handler_id i32)` | panggil handler event/timer/microtask dari host |
| `memory` | - | linear memory |

### Import

- Program WASI murni hanya mengimpor
  `wasi_snapshot_preview1.fd_write` dan `wasi_snapshot_preview1.proc_exit`.
- Bila program memakai builtin host Track B, module menambah 28 import
  `rupa_host` (total 30 import):
  - **DOM**: `dom_query`, `dom_create`, `dom_create_text`, `dom_set_text`,
    `dom_set_attr`, `dom_remove_attr`, `dom_set_prop`, `dom_append`,
    `dom_insert_before`, `dom_remove`, `dom_move`, `dom_add_event`,
    `dom_remove_event`, `dom_focus`, `dom_scroll_into_view`,
    `dom_batch_begin`, `dom_batch_end`.
  - **Platform**: `log_write`, `storage_get`, `storage_set`, `nav_push`,
    `nav_replace`, `nav_current`, `env_now_ms`, `env_random`, `timer_set`,
    `timer_clear`, `queue_microtask`.

Builtin Rupa untuk import host (Track B): `domQuery`, `domCreate`,
`domText`, `domSetText`, `domSetAttr`, `domSetProp`, `domAppend`,
`domInsertBefore`, `domRemove`, `domMove`, `domOn`, `domOff`, `domFocus`,
`domScrollIntoView`, `domBatchBegin`, `domBatchEnd`, `logWrite`,
`storageGet`, `storageSet`, `navPush`, `navReplace`, `navCurrent`,
`nowMs`, `random`, `timerSet`, `timerClear`, `queueMicrotask`.
`domQuery`/`domCreate`/`domText`/`storageGet`/`navCurrent`/`timerSet`
mengembalikan nilai; sisanya effect tanpa hasil. Node DOM adalah handle
integer; string hasil storage/nav memakai buffer 4096 byte (dipotong);
handler disimpan di tabel heap 1024 sel dan dipanggil lewat
`rupa_dispatch(handlerId)`.

Import `net_fetch`/`net_abort` dan resume async belum diimplementasi.

## WASI vs browser

- **WASI** (wasmtime/Node): dipakai untuk uji diferensial. Baru stdout
  (`fd_write`) dan exit code (`proc_exit`) yang didukung; args/env/fs
  belum.
- **Browser**: memakai bridge host generated (`dist/rupa-host.js`,
  Level A; lihat [0% JavaScript](zero-js.md) dan [Build Web](build-web.md)).
  Bridge menyediakan shim WASI + binding `rupa_host` DOM/platform, serta
  diuji lewat Node + fake DOM (`tests/wasm/host/run_bridge.mjs`); uji
  browser nyata belum dilakukan di mesin ini.

```sh
# contoh membangun & menjalankan aplikasi web WASM
cd experiment/webwasm
../../bin/rupa go build
../../bin/rupa go dev
```

## Batas saat ini

- Belum ada GC mark-sweep (Track B masih bump heap; `rupa_free`/`rupa_gc`
  stub).
- Belum ada reactive WASM, template `.rpx`, `fetch`/async resume, event
  payload/delegation penuh, atau `rupa test wasm`.
- `IR_CAST` baru menyalin nilai; `IR_MARK_PUB` hanya no-op.
- Builtin host DOM/platform hanya Track B (`--target wasm32`); Track A
  belum memetakannya.
- Ukuran dan waktu mulai ada di `design/wasm.md`; target budget ada di
  `todos/5_12_2026.md`. Contoh `experiment/webwasm` saat ini:
  `app.wasm` 14168 B / 5204 B gzip, bridge 11438 B / 3201 B gzip.
