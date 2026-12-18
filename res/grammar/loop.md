# Loop Grammar

Grammar loop membentuk node loop dari kind, condition, dan body.

## For loop

Source:

```rupa
for i < 10 {
    print(i)
}
```

AST:

```rupa
Program:
  Loop: for
    Condition: Binary: <
      Left: Identifier: i
      Right: Number: 10
    Body: Block
      Print:
        Identifier: i
```

## Rev loop

Source:

```rupa
rev i > 0 {
    print(i)
}
```

AST:

```rupa
Program:
  Loop: rev
    Condition: Binary: >
      Left: Identifier: i
      Right: Number: 0
    Body: Block
      Print:
        Identifier: i
```

## Infinite loop

Source:

```rupa
for _ {
    print("x")
}
```

AST:

```rupa
Program:
  Loop: for
    Body: Block
      Print:
        String: "x"
```

`for _` dan `rev _` tidak punya Condition (`condition = -1`); wildcard
`_` bukan variable. Bentuk `:` dan blok sama-sama diterima. `rev _`
tetap loop tanpa kondisi; arah mundur ditulis manual lewat counter
(mis. `j -= 1` lalu `break` saat `j == 0`).

## While loop

Source:

```rupa
while x < 10 {
    print(x)
    x++
}
```

AST:

```rupa
Program:
  Loop: while
    Condition: Binary: <
      Left: Identifier: x
      Right: Number: 10
    Body: Block
      Print:
        Identifier: x
      Update: postfix ++
        Identifier: x
```

## For-in loop

Source:

```rupa
for c in chars {
    print(c.name)
}
```

AST:

```rupa
Program:
  Loop: forin (binding c)
    Condition: Identifier: chars
    Body: Block
      Print:
        Member:
          Identifier: c
          Identifier: name
```

`iterName` menyimpan binding (`c`), sedangkan `condition` menyimpan
ekspresi iterable.

## Loop with break/continue

Source:

```rupa
for i < 10 {
    if i == 3: continue
    if i == 7: break
    print(i)
}
```

AST:

```rupa
Program:
  Loop: for
    Condition: Binary: <
      Left: Identifier: i
      Right: Number: 10
    Body: Block
      If:
        Condition: Binary: ==
          Left: Identifier: i
          Right: Number: 3
        Body: Continue
      If:
        Condition: Binary: ==
          Left: Identifier: i
          Right: Number: 7
        Body: Break
      Print:
        Identifier: i
```
