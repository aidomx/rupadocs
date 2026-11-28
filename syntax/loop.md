# Loop

## Apa yang bisa ditulis?

```rupa
i = 10
for i: print(i)
```

With condition:

```rupa
for i < 10: print(i)
```

With block:

```rupa
for i < 10 {
    print(i)
}
```

Reverse loop:

```rupa
rev i > 0 {
    print(i)
}
```

Header panjang — init;condition (gaya C-style terbatas):

```rupa
for i = 0; i < 10 {
    print(i)
}
```

Mundur:

```rupa
rev i = 10; i > 0 {
    print(i)
}
```

While loop:

```rupa
x = 0
while x < 10 {
    print(x)
    x++
}
```

Iterasi elemen array (`for in`):

```rupa
chars = [
    { name: "wizard" },
    { name: "goblin" }
]
for c in chars: print(c.name)
```

Bentuk blok juga berlaku:

```rupa
for c in chars {
    print(c.name)
}
```

## Kapan digunakan?

Gunakan `for` untuk iterasi maju, `rev` untuk iterasi mundur, dan `while` untuk iterasi berdasarkan condition.

## Apa hasilnya?

Loop menjalankan body berulang kali sampai condition tidak terpenuhi. Gunakan `break` untuk keluar dan `continue` untuk skip iterasi.

### Contoh execution

```rupa
for i < 5 {
    print(i)
}
```

Output:
```
0
1
2
3
4
```

```rupa
for i = 0; i < 5 {
    print(i)
}
```

Output:
```
0
1
2
3
4
```

Mundur — `rev` dengan init, condition menurun:

```rupa
rev i = 3; i > 0 {
    print(i)
}
```

Output:
```
3
2
1
```

```rupa
x = 0
while x < 5 {
    print(x)
    x++
}
```

## `for in` — iterasi array

`for <nama> in <array>` mengisi `<nama>` dengan elemen array satu per
satu. Iterable dievaluasi **sekali** saat loop mulai. `break` dan
`continue` bekerja seperti loop lain. Iterable non-array = `TypeError`.

Binding mengikuti aturan yang sama dengan loop range: bila `<nama>`
belum ada sebelum loop, ia dilepas setelah loop; bila sudah ada, ia
tetap hidup dengan nilai elemen terakhir.

## Binding variabel loop (sejak 2026-09-28)

Bila variabel loop **belum ada** sebelum loop, ia adalah milik loop —
dilepas setelah loop selesai:

```rupa
for i < 10 {}
print(i)        // ❌ ReferenceError: i is not defined
```

Bila variabel **sudah dideklarasikan**, ia tetap hidup setelah loop dengan
nilai akhirnya (`for` = bound, `rev` = nilai pertama yang gagal kondisi):

```rupa
i = 0
for i < 10 {}
print(i)        // 10
```

Aturan yang sama berlaku untuk `rev`. Body tetap bisa memakai variabel loop
selama loop berjalan.

Output:
```
0
1
2
3
4
```

```rupa
for i < 10 {
    if i == 3: continue
    if i == 7: break
    print(i)
}
```

Output:
```
0
1
2
4
5
6
```
