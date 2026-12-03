# String

Modul `string` menyediakan operasi string dalam bentuk fungsi. String juga mendukung akses method langsung seperti `name.upper()`; lihat [String Methods](../../syntax/string.md).

```rupa
import strings from rupa
```

## Fungsi

```rupa
name = " Rupa "

print(strings.length(name))
print(strings.upper(name))
print(strings.lower(name))
print(strings.trim(name))
print(strings.contains(name, "up"))
print(strings.startsWith(name, " Ru"))
print(strings.endsWith(name, "pa "))
print(strings.replace(name, "Rupa", "Rupa Language"))
print(strings.replaceAll("a-b-c", "-", "/"))
print(strings.join(["a", "b", "c"], ", "))
```

| Fungsi | Parameter | Return |
|---|---|---|
| `length(value)` | string | number |
| `upper(value)` | string | string |
| `lower(value)` | string | string |
| `trim(value)` | string | string |
| `contains(value, search)` | dua string | boolean |
| `startsWith(value, prefix)` | dua string | boolean |
| `endsWith(value, suffix)` | dua string | boolean |
| `replace(value, old, new)` | tiga string | string — hanya kemunculan pertama |
| `replaceAll(value, old, new)` | tiga string | string — semua kemunculan |
| `join(list, sep)` | array string + separator | string — satu alokasi |
| `indexOf(value, search, start?)` | string + offset opsional | number — `-1` bila tidak ada |

## Method langsung

API module di atas juga tersedia melalui receiver string:

```rupa
name = " Rupa "

print(name.length)
print(name.trim().upper())
print(name.contains("up"))
print(name.replace("Rupa", "Rupa Language"))
```
