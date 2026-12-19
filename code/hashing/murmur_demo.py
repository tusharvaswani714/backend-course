import mmh3

WORDS = ["apple", "banana", "cherry", "date", "elderberry"]

COLLISIONS = [
    ("zxfstbvl", "lfuhwkvo"),
    ("vpxfrgli", "jkqgfpkv"),
    ("felcflyl", "geavaaui"),
]


def murmur(value):
    return mmh3.hash(value, signed=False)


def show_hashes():
    print("input        murmur3 (32-bit)")
    for word in WORDS:
        print(f"{word:12} {murmur(word)}")


def show_sorting():
    print()
    print("inputs sorted:       ", sorted(WORDS))
    by_hash = sorted(WORDS, key=murmur)
    print("inputs sorted by hash:", by_hash)
    print("same order?          ", by_hash == sorted(WORDS))


def show_collisions():
    print()
    for a, b in COLLISIONS:
        same = murmur(a) == murmur(b)
        print(f"{a} and {b} both hash to {murmur(a)}: {same}")
        assert same and a != b


if __name__ == "__main__":
    show_hashes()
    show_sorting()
    show_collisions()
