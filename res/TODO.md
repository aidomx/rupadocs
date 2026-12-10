# TODO — Rupa Language

> Status fitur: siap, dalam pengembangan, belum ada.
> Terakhir diperbarui: 9 Desember 2026.

---

## Ringkasan

| Kategori          | Status                                              |
| ----------------- | --------------------------------------------------- |
| Syntax & Grammar  | Inti bahasa siap; beberapa fitur lanjutan belum      |
| Standard Library  | 17 modul native C + 6 package Rupa                  |
| Module System     | Import/export, namespace, policy, alias path siap   |
| REPL & Editor     | REPL dan editor TUI jalan                           |
| Compiler          | IR default, codegen C siap; `rupa go build` siap    |
| Testing           | 9 kategori, semua lulus (1 stress fail by-design)   |
| Documentation     | Ditulis markdown di `rupadocs/res`, dibangun Rupa   |

Testing terakhir: syntax **65/65**, AST **8/8**, IR **65/65**, IR exec
**65/65**, execution **35/35** (19 file `repl_*` tidak ikut batch
`exec`), semantic **6/6**, formatter **3/3**, codegen **18/18**.
Stress: **3/4** — `tests/stress/index.rp` memang memicu LexerError
untuk menguji tampilan error.

---

## 1. Syntax & Grammar

### ✅ Siap

Literal, Print, Assignment, Expression, String (termasuk interpolasi
`{expr}` dan `{{expr}}`), Array, Object, If/Else, Block, Function,
Return, Loop (while/for-init/rev), Case, Call, Struct, Enum, Annotation,
Update/Increment (compound `+=` dst.), Import, Export, Control Flow,
Fallback, Then, Member Access, Comment, Class (termasuk `class main`).

| Fitur | Catatan |
| ----- | ------- |
| Number 64-bit | `sizeof(number)` = 8; print `%lld` |
| Return-type + void | Dicek di interpreter dan IR |
| Class | `Name: Type {}`; method, `construct()`, `class main` sebagai entry |
| Enum | Member eksplisit + auto-increment |
| Ternary | `cond ? a : b`, pipe `c \| v \| else`, cascade `c -> v \| else` |
| Loop for-init | `for i = 0; i < 10 {` / `rev i = 10; i > 0 {` |
| Print pola 3 & 4 | printf-style, stream target `print(stderr, …)` |
| Color | Hex literal `#rgb`/`#rrggbb`, `U_RED`, enum member `color` |
| Statement satu baris | `x = 1; y = 2` dan `x = 1, y = 2` |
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

For loop penuh (segmen increment), Destructuring, Try/Catch,
Generator/Iterator, Decorator.

Try/Catch dicek ulang: belum ada di lexer (tidak ada keyword), grammar,
AST, interpreter, maupun IR — jadi memang belum didukung. Belum ada
desain/rencana implementasinya; penanganan error saat ini lewat status
`ERROR` pada promise dan `fallback`/`then`.

---

## 2. Standard Library

### ✅ Modul native C (17)

`os`, `io`, `strings`, `html`, `json`, `thread`, `http`, `net`, `crypto`,
`datetime`, `regex`, `fsbase`, `spec`, `collections`, `rpx`, `process`,
`perf` — didaftarkan di `bade/src/stdlib.c`, dipakai lewat
`import … from rupa`. Dokumentasi di
[modules/syntax](modules/syntax/index.md) dan
[modules/grammar](modules/grammar/index.md).

### ✅ Package Rupa (6)

`sys`, `fs`, `math`, `database`, `view`, `markdown` — ditulis murni dengan
Rupa di `rupamod/`, dikemas ke `modules/rupa_modules.tar` saat build.

Di luar hitungan: rupamemory (`sizeof`, blok ops `ccpy`/`cmove`/`cset`,
keluarga `dup`) adalah builtin global tanpa import. Alokasi satu pintu
lewat `mc`/`mcc`/`remc` + `new T()`; keluarga `pin`/`elpin`/`repin`
sudah dihapus, `new Contract`/`new Recontract` digantikan API C-style.

---

## 3. Module System

### ✅ Siap

Import `* as`, selective, alias per-entry (`import a, b as c`), export
selective dan `export *`, namespace export block, dotted-path export,
deteksi duplicate export, arsip modul (`modules/rupa_modules.tar`),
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

### 🔨 Dalam Pengembangan

Bracket pair matching pada indentasi nested (lihat
`tests/execution/repl_struct.rp`).

---

## 5. Compiler

### ✅ Siap

- IR pipeline (`core/src/compiler/ir/`): `rupa <file.rp>` berjalan lewat
  IR; interpreter AST tetap tersedia sebagai fallback.
- Codegen C (`core/src/compiler/codegen/c.c`): `rupa <file.rp> -o <bin>`
  meng-emit C lalu mengompilasinya menjadi binary.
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
| syntax     | 65     | PASS   |
| ast        | 8      | PASS   |
| ir         | 65     | PASS   |
| irexec     | 65     | PASS   |
| exec       | 35     | PASS   |
| semantic   | 6      | PASS   |
| stress     | 3/4    | PASS (1 by-design) |
| fmt        | 3      | PASS   |
| codegen    | 18     | PASS   |

Batch runner: `rupa test [kategori]`, `rupa -lt [kategori]` untuk daftar
file, dan `rupa test <kategori> <n,n>` untuk memilih nomor file.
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

### Low

- For loop penuh (segmen increment)
- Package registry / version pinning
