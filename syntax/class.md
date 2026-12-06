# Class

## Apa yang bisa ditulis?

Class dideklarasikan dengan penanda `: Type` yang merujuk struct yang
sudah ada. Keyword `class` **opsional** — kedua bentuk berikut sama:

```rupa
MonsterType {}

Monster: MonsterType {
    construct() {
        this.set(null)
    }
}

class Monster: MonsterType {
    construct() {
        this.set(null)
    }
}
```

Prefix `pub` membuat class menjadi bagian export surface module (default
private), dan boleh digabung dengan keyword `class`:

```rupa
pub class Greeter: void {
    hello() {
        return "hi"
    }
}
```

## Kapan digunakan?

Gunakan class ketika struct butuh **perilaku** (method), bukan hanya data.
Struct = data, class = presentation di atas struct. Deklarasi `main extends
Monster {}` juga membentuk class — `extends` otomatis menandai class tanpa
perlu anotasi tambahan.

## Apa hasilnya?

`Name: Type {}` (atau `class Name: Type {}`) menghasilkan deklarasi class:
nama class, type yang dirujuk, dan body berisi method. Di AST dikenali
sebagai node `Class` (terpisah dari `Struct`), dan formatter
mempertahankan anotasi `: Type` serta prefix `pub`/`class` saat round-trip
(`rupa fmt`).

### Catatan status

Fitur dalam pengembangan. Yang sudah aktif:

- Parsing `Name: Type {}` → node Class (interpreter + IR).
- Registrasi type + layout field sejajar struct.
- Method di body dikenali sebagai function declaration.
- `construct()` dijalankan otomatis saat deklarasi untuk class biasa
  (sifat sementara untuk debugging).
- `class main` didukung sebagai entry point, setara `main()` function.
  Untuk class bernama `main`, auto-construct saat deklarasi dilewati;
  runner yang memanggil `construct()` — page runner per request (dengan
  `this` = instance dan `req`/`res` opsional), script runner sekali di
  akhir program.

Yang belum aktif: closure penuh di method, `super` dispatch, `@created`,
`@input`. Nama constructor ditetapkan `construct()`.

Entry point: `main` boleh function atau class. Pada `rupa go`, halaman
`app/main.rp` boleh berisi `main()` atau `class main { construct() }`;
keduanya dipanggil per request dan return string-nya menjadi body halaman.
