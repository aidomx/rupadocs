# TODO — Rupa Language

> Status fitur: siap, dalam pengembangan, belum ada.
> Terakhir diperbarui: 20 Desember 2026.

---

## Ringkasan

| Kategori          | Status                                              |
| ----------------- | --------------------------------------------------- |
| Syntax & Grammar  | Inti bahasa siap; beberapa fitur lanjutan belum      |
| Standard Library  | 17 modul native C + 6 package Rupa                  |
| Module System     | Import/export, namespace, policy, alias path siap   |
| REPL & Editor     | REPL dan editor TUI jalan                           |
| Compiler          | IR default, codegen C + WASM siap (subset); `rupa go build` siap |
| Testing           | 11 kategori; `wasm` 25/25, suite lain sesuai catatan |
| Documentation     | Ditulis markdown di `rupadocs/res`, dibangun Rupa   |

Testing terakhir (9 Des 2026, suite selain wasm): syntax **68/68**, AST
**8/8**, IR **68/68**, IR exec **68/68**, execution **41/41**, REPL
**21/21**, semantic **6/6**, formatter **3/3**, codegen **19/19**.
Stress: **3/3**. Status 26 Des 2026: `rupa test wasm` **25/25**
(24 differential Track B/A vs interpreter, termasuk `async_await.rp`,
`stream.rp`, `string_slot.rp`, `try.rp`, `sizeof.rp`, `stdlib.rp`, +
`unsupported.rp` expect-fail untuk `new T(n)`), `rupa test codegen` **22/22**,
`reactive.rp`/`dom.rp`/`view_render.rp` lulus. Uji mock host/bridge
(`tests/wasm/host/`) dan pemeriksa budget `check_budget.mjs` lulus;
CI `.github/workflows/wasm.yml` ditambahkan.

---

## 1. Syntax & Grammar

### ✅ Siap

Literal, Print, Assignment, Expression, String (termasuk interpolasi
`{expr}` dan `{{expr}}`), Array, Object, If/Else, Block, Function,
Return, Loop (while/for-init/rev/step), Case, Call, Struct, Enum, Annotation,
Update/Increment (compound `+=` dst.), Import, Export, Control Flow,
Fallback, Then, Try/Catch (`try { ... } catch(error) { ... }`), Destructuring,
Member Access, Comment, Class (termasuk `class main`).

| Fitur | Catatan |
| ----- | ------- |
| Number 64-bit | `sizeof(number)` = 8; print `%lld` |
| Return-type + void | Dicek di interpreter dan IR |
| Class | `Name: Type {}`; method, `construct()`, `class main` sebagai entry |
| Enum | Member eksplisit + auto-increment |
| Ternary | `cond ? a : b`, pipe `c \| v \| else`, cascade `c -> v \| else` |
| Loop for-init | `for i = 0; i < 10 {` / `rev i = 10; i > 0 {` |
| Loop step | `for i = 0; i < 10; i += 2 {` (step ganti +1/-1) |
| Print pola 3 & 4 | printf-style, stream target `print(stderr, …)` |
| Color | Hex literal `#rgb`/`#rrggbb`, `U_RED`, enum member `color` |
| Statement satu baris | `x = 1; y = 2` dan `x = 1, y = 2` |
| Destructuring | `[a, b] = arr`, `{name, age} = obj`, `{key: var}`, `...rest` |
| Loop binding | `for i < 10 {}` tanpa deklarasi; `i` undefined setelah loop |
| pub | `pub f() {}` / `pub x = 10`; default private |
| Namespace file-level | `namespace user` tanpa blok; member private → PrivateError |
| Interpolasi `{expr}` | Ekspresi penuh di dalam kurung tunggal, escape `\{`/`\}` |
| Ekspresi multi-baris | Baris baru setelah operator infix melanjutkan ekspresi |
| Memori | `mc(n)` malloc, `mcc(count, size)` calloc, `remc(ptr, n)` realloc |
| View binding | `{{path}}`/`{{{path}}}`, `repeat`, `if`, `<include>`, `renderAll` |

### 🔨 Dalam Pengembangan

| Fitur | Catatan |
| ----- | ------- |
| Async/Await | `async fn() {}` / `fn(): promise`, `(await expr){loader, timeout}`, `loader(resolve, reject)` untuk alur callback, error → status ERROR sudah jalan; sisa: scheduler/konkurensi, lalu hapus `async expr -> {...}` lama. `then`/chaining tidak perlu karena loader sudah memilih hasil |
| Class lanjutan | closure penuh di method, `super`, `@created`, `@input` |

### ❌ Belum Tersedia

Generator/Iterator lazy — `yield` sudah ada sebagai gula array; belum lazy.

Penanganan error lain tetap lewat status `ERROR` pada promise dan
`fallback`/`then`. `try`/`catch` menangkap error runtime: statement di
dalam `try` berhenti pada error pertama, pesannya di-bind ke variable
catch, lalu program lanjut setelah `catch`.

---

## 2. Standard Library

### ✅ Modul native C (17)

`os`, `io`, `strings`, `html`, `json`, `thread`, `http`, `net`, `crypto`,
`datetime`, `regex`, `fsbase`, `spec`, `collections`, `rpx`, `process`,
`perf` — didaftarkan di `bade/src/stdlib.c`, dipakai lewat
`import … from rupa`. Dokumentasi di
[modules/syntax](modules/syntax/index.md) dan
[modules/grammar](modules/grammar/index.md).

### ✅ Package Rupa (8)

`sys`, `fs`, `math`, `database`, `view`, `markdown`, `reactive`, `dom` —
ditulis murni dengan Rupa di `rupamod/`, dikemas ke
`~/.rupa/rupa_modules.tar` saat build.

Di luar hitungan: rupamemory (`sizeof`, blok ops `ccpy`/`cmove`/`cset`,
keluarga `dup`) adalah builtin global tanpa import. Alokasi satu pintu
lewat `mc`/`mcc`/`remc` + `new T()`; keluarga `pin`/`elpin`/`repin`
sudah dihapus, `new Contract`/`new Recontract` digantikan API C-style.

---

## 3. Module System

### ✅ Siap

Import `* as`, selective, alias per-entry (`import a, b as c`), export
selective dan `export *`, namespace export block, dotted-path export,
deteksi duplicate export, arsip modul (`~/.rupa/rupa_modules.tar`),
module cache (satu file = satu eksekusi per run), ImportError/PrivateError
spesifik, policy `-> { name: private }`, package boundary lewat rantai
index, dan `alias_paths` (`@app`, …) untuk path per-project.

Bentuk import/export kanonik: `import * as x`, `import x, y`,
`export *`, `export x, y` + re-export. Member chain (`x.y`), wildcard
member (`x.*`), source alias (`from X as m`), dan bare import bukan
bagian grammar.

Detail: [Import](syntax/import.md), [Export](syntax/export.md).

### ❌ Belum Tersedia

Package registry (npm-like), version pinning, lock file.

---

## 4. Formatter & REPL

### ✅ Formatter

Format file/stdin, spasi operator, comment, blank line, import
round-trip, self-heal import, conditional assign; self-check 3/3.

### ✅ REPL & Editor

Interactive REPL, line numbers, indentation, command, multiline input,
backspace rollback, history; editor TUI di `core/src/editor/`.

Indentasi nested mengikuti pasangan bracket: baris yang dimulai `}`
turun satu level dan sejajar dengan `{` pembukanya (0 spasi untuk blok
terluar), dihitung ulang tiap refresh display.

---

## 5. Compiler

### ✅ Siap

- IR pipeline (`core/src/compiler/ir/`): `rupa <file.rp>` berjalan lewat
  IR; interpreter AST tetap tersedia sebagai fallback.
- Codegen C (`codegen/src/c.c`): `rupa <file.rp> -o <bin>`
  meng-emit C lalu mengompilasinya menjadi binary.
- Backend WebAssembly: `rupa <file.rp> --target wasm32 -o out.wasm`
  (Track B, encoder biner mandiri, tanpa clang) dan `--target wasm32-c`
  (Track A, C standalone + clang wasm32-wasi). Alias `--backend=wasm` dan
  `--no-cc`. Subset: nilai inti, aritmetika, kontrol, fungsi, closure,
  enum konstan, class/struct, import modul lokal, host ABI DOM/platform
  (`--target wasm32`). Fitur di luar subset (`sizeof(handle)`, `new T(n)`,
  await beropsi loader/timeout, legacy `async expr`, modul stdlib `rupa.*`,
  enum `color`) ditolak dengan error jelas. `try`/`catch`, `sizeof(Type)`,
  dan `: promise`/`async` + plain `await` sudah didukung.
- Web client WASM: `rupa go build`/`dev` pada proyek `.spec` dengan
  `wasm: true` menghasilkan `dist/app.wasm`, `dist/rupa-host.js`,
  `dist/index.html`, `dist/manifest.json`; `--audit-js` memindai source
  `.js/.mjs/.cjs` rekursif dan template bridge ditolak bila memuat
  `eval`/`Function`.
- `rupa go build` meng-emit situs statis otomatis dari route `serve.rp`
  (app-style): route di-crawl dari `/`, HTML ditulis sebagai
  `<path>/index.html`, aset ikut, `404.html` dari `app.notFound()`. Tujuan
  diatur `build: "{root}/dist"` di `.spec`; `build.rp` hanya escape hatch.

### 🔨 Dalam Pengembangan

Cakupan codegen untuk seluruh fitur bahasa (suite `tests/codegen/`).

---

## 6. Testing

| Suite      | Jumlah | Status |
| ---------- | ------ | ------ |
| syntax     | 68     | PASS   |
| ast        | 8      | PASS   |
| ir         | 68     | PASS   |
| irexec     | 68     | PASS   |
| exec       | 41     | PASS   |
| repl       | 21     | PASS   |
| semantic   | 6      | PASS   |
| stress     | 3      | PASS   |
| fmt        | 3      | PASS   |
| codegen    | 19     | PASS   |
| wasm       | 19     | PASS   |

Batch runner: `rupa test [kategori]`, `rupa -lt [kategori]` untuk daftar
file, dan `rupa test <kategori> <n,n>` untuk memilih nomor file.
Khusus `rupa test wasm`: differential backend WASM vs interpreter lewat
wasmtime (butuh `wasmtime`; Track A butuh `clang`).
Rincian: `rupa help test`.

---

## 7. Documentation

### ✅ Siap

Dokumentasi ditulis sebagai markdown di `rupadocs/res/` dan dirender
Rupa sendiri (`view.engine: markdown`), lalu di-emit statis lewat
`rupa go build` yang meng-crawl route `rupadocs/serve.rp`. Struktur
navigasi dibentuk dari
`resources.pages`; semua halaman syntax, grammar, dan modul (syntax +
grammar) sudah tersedia, termasuk `html`, `markdown`, `process`, `perf`,
`fs`, `view`, dan `collections`.

### ❌ Belum

Tidak ada halaman yang menunggu dibuat; halaman baru mengikuti modul
atau fitur baru di `rupamod/`, `bade/src/`, dan `core/src/`.

---

## 8. Pending Tasks

### High

- (kosong)

### Medium

- Class lanjutan: closure penuh di method, `super`, `@created`, `@input`
- `new string()` dan interaksi `const` × `del`
- Cakupan codegen C untuk semua fitur (bandingkan dengan interpreter)
- Backend WASM: GC mark-sweep, `sizeof`/`new T(n)`, module stdlib
  `rupa.*`, reactive/template `.rpx`, async/fetch lanjutan

### Low

- Package registry / version pinning
