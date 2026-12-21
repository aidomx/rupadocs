# Annotation

## Apa yang bisa ditulis?

```rupa
name: string
age: number
price: float
values: number[]
```

Dengan value:

```rupa
x: number = 1
name: string = "Rupa"
values: number[] = [1, 2, 3]
empty: number[] = []
```

## Kapan digunakan?

Gunakan annotation untuk mendeklarasikan variable dengan type tertentu. Type annotation bersifat opsional.

## Apa hasilnya?

Annotation membuat binding dengan type information. Jika tidak ada value, hanya type yang dideklarasikan.

### Contoh execution

```rupa
count: number = 42
print(count)
```

Output: `42`

```rupa
name: string = "hello"
print(name)
```

Output: `hello`

```rupa
active: boolean = true
print(active)
```

Output: `true`

```rupa
pi: decimal = 3.14
print(pi)
```

Output: `3.14`

### Type annotation without value

```rupa
x: number
y: string
```

Ini hanya mendeklarasikan type tanpa value.


### Array type annotation

Gunakan `[]` setelah type untuk menyatakan array dengan element bertype tersebut.

```rupa
numbers: number[] = [1, 2, 3]
names: string[] = ["Rupa", "C"]
empty: number[] = []
```

Nested array menggunakan lebih dari satu `[]`:

```rupa
matrix: number[][] = [[1, 2], [3, 4]]
```

Array kosong tetap dapat diberi tipe; karena tidak memiliki element, validasi element tidak menghasilkan error:

```rupa
empty: number[] = []
```

Element yang tidak sesuai type akan menghasilkan error:

```rupa
numbers: number[] = [1, "a"] // error
```

Array juga bisa dibuat dari alokasi mentah `mc`/`mcc`. Anotasi `T[]`
memasang tipe elemen ke handle, jadi akses indeks memakai ukuran `T`:

```rupa
nums: number[] = mc(4 * sizeof(number))
nums[0] = 42

Point { x: number y: number }
points: Point[] = mc(2 * sizeof(Point))
points[0].x = 7
```

## Kontrak type bersifat permanen

Setelah name dideklarasikan dengan type, **semua** assignment berikutnya
— dengan atau tanpa annotation — divalidasi terhadap type itu:

```rupa
x: number = 1
x = 2        // ok
x = "dua"    // TypeError: expected 'number', got 'string'
```

Deklarasi tanpa value juga mengikat type, jadi nilainya bisa diisi
kemudian:

```rupa
x: number
x = 2        // ok
```

Bila deklarasi awal gagal, type tetap tercatat dan assignment
berikutnya tetap dicek — tidak berubah menjadi variable tanpa type.

Pada file (`rupa file.rp`), pelanggaran type menghentikan program dengan
exit code `1`. Pada stdin (`rupa -`), `-e`, dan REPL, error dilaporkan ke
stderr tetapi eksekusi lanjut.

## Tipe FILE

`FILE` adalah type untuk **handle file** dari [`fs.open`](../modules/syntax/fs.md)
/ `fs.openMode`, bukan untuk path atau isi file. Kontraknya ketat:

```rupa
import fs from rupa

fh: FILE = fs.open("data.txt")     // ok
println(fs.readLine(fh))
fs.close(fh)
```

Nilai yang sah hanya handle (object bertag `__file` berisi pointer bukan
0). Nilai lain ditolak:

```rupa
ws: FILE = fs.read("data.txt")  // TypeError: expected 'FILE', got 'string'
ws: FILE = 1                    // TypeError: expected 'FILE', got 'number'
```

Reassignment juga mengikuti kontrak yang sama; nilai lama
dipertahankan bila nilai baru bukan handle:

```rupa
fh: FILE = fs.open("a.txt")
fh = 1                          // TypeError — fh tetap handle
fh = fs.open("b.txt")           // ok
```

Deklarasi tanpa value tetap boleh, lalu diisi handle:

```rupa
fh: FILE
fh = fs.open("a.txt")
```

Ringkas: `FILE` = handle yang wajib ditutup; path tetap string biasa.
