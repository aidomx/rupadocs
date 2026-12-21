# Client Template

Template `.rpx` Rupa saat ini dirender di server oleh `rupa.view`
(`render`, `renderAll`, `renderDocument`, `renderHydratable`). Compiler
template client `.rpx` → descriptor/DOM belum ada, jadi halaman ini
mencatat sintaks server yang dipakai ulang dan API binding client yang
sudah tersedia.

## Template server

- `{{path}}` meng-escape teks; `{{{path}}}` menyisipkan HTML tepercaya.
- `repeat="slot"` menggandakan elemen untuk tiap item array; scope item
  menyediakan `{{@index}}`, `{{@first}}`, `{{@last}}` dengan fallback ke
  scope induk.
- `if="path"` / `if="!path"` menghapus elemen saat nilai falsy/truthy.
- `<include src="...">`, shorthand `<Layout>`, serta `meta`/`styles`/
  `favicon`/`components` membentuk dokumen penuh.

Lihat [View](../modules/syntax/view.md) dan
[SSR dan Hydration](../guide/ssr-hydration.md).

## Binding client yang ada

`rupa.dom` menyediakan binding berbasis signal di atas host adapter:

| API | Efek |
|---|---|
| `dom.bindText(target, source)` | `textContent` mengikuti sumber |
| `dom.bindAttr(target, name, source)` | atribut mengikuti sumber (`null` menghapus) |
| `dom.bindClass(target, name, source)` | class mengikuti truthiness |
| `dom.bindValue(target, source)` | properti `value` + event input |
| `dom.bindChecked(target, source)` | properti `checked` + event change |

Semua binding mengembalikan `dispose()` dan berjalan di interpreter/
native. `dom.bindValue`/`dom.bindChecked` juga melepas listener host lewat
`dom.off` saat di-dispose atau saat scope pemilik unmount (`onCleanup`).
`dom.on`/marker `@onclick:target` menghubungkan event ke handler Rupa.
Referensi lengkap ada di [Modules — dom](../modules/syntax/dom.md).

## Belum tersedia

- Compiler `.rpx` client ke descriptor atau kode DOM untuk WASM.
- Sintaks client `on:`, `bind:value`, `bind:checked`, `key`, dan
  `class:`.
- Integrasi `keyedDiff` ke operasi host `domMove`/`domInsertBefore`.
- `hydrate(template, scope)` di runtime WebAssembly.
