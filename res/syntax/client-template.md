# Client Template

Template `.rpx` Rupa dirender di server oleh `rupa.view` (`render`,
`renderAll`, `renderDocument`, `renderHydratable`). Untuk client WASM,
template tidak dikompilasi ulang: server merender DOM, lalu WASM hanya
menghidrasi DOM yang sudah ada lewat `rupa.dom` (lihat bagian bawah). API
binding client berbasis signal tersedia di `rupa.dom`.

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

## SSR + hydrate WASM

Untuk proyek `wasm: true` yang memiliki `serve.rp` dan `app/client.rp`:

1. `app/main.rp` merender halaman dari `.rpx` dengan `renderDocument`
   (template punya marker `id="@nama"`, mis. `id="@add"`, `id="@todos"`).
2. `serve.rp` menyajikan halaman di `/` dan aset WASM di `/__rupa`
   (`dist/`), CSS di `/assets`.
3. `app/client.rp` dikompilasi ke `dist/app.wasm`. Client memakai
   `import dom from rupa.dom` untuk mencari elemen marker, memasang event,
   dan memperbarui DOM.

```rupa
import dom from rupa.dom

dom.hydrate()
dom.on("@add", "click", () => addNew())
dom.text("@open", 0)
```

Adapter WASM `rupamod/dom/wasm.rp` memetakan subset API ke builtin host
`dom*`: `query`, `text`, `attr`, `prop`, `on`, `off`, `value`, `create`,
`createText`, `append`, `appendNode`, `remove`, `clear`, `focus`,
`textNode`/`attrNode`/`propNode`/`onNode`, dan `hydrate`. Selector `@nama`
diterjemahkan bridge menjadi `[id="@nama"]`. Bridge memuat manifest dan
`app.wasm` relatif terhadap lokasi dirinya (`import.meta.url`).

`rupa go dev` menjalankan server SSR + watcher wasm/reload. `rupa go build`
menulis halaman SSR ke `dist/index.html`, menyalin wasm/manifest ke
`dist/__rupa/`, dan tetap menyertakan aset di `dist/assets/`.

## Belum tersedia

- Modul stdlib `rupa.*` lain di WASM di luar `rupa.dom` (belum ada adapter
  `wasm.rp`).
- Sintaks client `bind:value`, `bind:checked`, `key`, dan `class:` di
  template server.
- Integrasi `keyedDiff` ke operasi host `domMove`/`domInsertBefore`.
- Perbandingan `data-rid` server vs client atau update granular per node.
