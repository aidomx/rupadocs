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
- `construct()` dijalankan otomatis saat deklarasi (sifat sementara untuk
  debugging, karena `rupa go` belum aktif).

Yang belum aktif: `this`/closure di runtime, `super` dispatch, `@created`,
`@input`. Nama constructor ditetapkan `construct()`.

Rencana entry point: class **bukan** entry point script mode — nanti
`rupa <file.rp>` menolak auto-run class-main; menjalankannya adalah peran
`rupa go` (design `rupa_go.txt`: runner class, prioritas target web).
