import timeit
from pathlib import Path

def build_shift_table(pattern: str) -> dict:
    table = {}
    length = len(pattern)

    for index, char in enumerate(pattern[:-1]):
        table[char] = length - index - 1

    table.setdefault(pattern[-1], length)
    return table

def boyer_moore_search(text: str, pattern: str) -> int:
    if not pattern:
        return 0

    pattern_length = len(pattern)
    text_length = len(text)

    if pattern_length > text_length:
        return -1

    shift_table = build_shift_table(pattern)
    index = 0

    while index <= text_length - pattern_length:
        j = pattern_length - 1

        while j >= 0 and text[index + j] == pattern[j]:
            j -= 1

        if j < 0:
            return index

        bad_char = text[index + pattern_length - 1]
        index += shift_table.get(bad_char, pattern_length)

    return -1

def compute_lps(pattern: str) -> list[int]:
    lps = [0] * len(pattern)
    length = 0
    index = 1

    while index < len(pattern):
        if pattern[index] == pattern[length]:
            length += 1
            lps[index] = length
            index += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[index] = 0
                index += 1

    return lps

def kmp_search(text: str, pattern: str) -> int:
    if not pattern:
        return 0

    lps = compute_lps(pattern)
    i = 0
    j = 0

    while i < len(text):
        if text[i] == pattern[j]:
            i += 1
            j += 1

        if j == len(pattern):
            return i - j
        elif i < len(text) and text[i] != pattern[j]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return -1

def rabin_karp_search(text: str, pattern: str) -> int:
    if not pattern:
        return 0

    pattern_length = len(pattern)
    text_length = len(text)

    if pattern_length > text_length:
        return -1

    base = 256
    prime = 101

    pattern_hash = 0
    window_hash = 0
    high_order = 1

    for _ in range(pattern_length - 1):
        high_order = (high_order * base) % prime

    for i in range(pattern_length):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % prime
        window_hash = (base * window_hash + ord(text[i])) % prime

    for i in range(text_length - pattern_length + 1):
        if pattern_hash == window_hash:
            if text[i:i + pattern_length] == pattern:
                return i

        if i < text_length - pattern_length:
            window_hash = (
                base * (window_hash - ord(text[i]) * high_order)
                + ord(text[i + pattern_length])
            ) % prime

            if window_hash < 0:
                window_hash += prime

    return -1

def read_text_file(file_name: str) -> str:
    path = Path(file_name)

    if not path.exists():
        raise FileNotFoundError(
            f"Файл {file_name} не знайдено. "
            f"Покладіть article1.txt та article2.txt поруч із main.py"
        )

    return path.read_text(encoding="utf-8")

def measure_time(function, text: str, pattern: str, number: int = 100) -> float:
    return timeit.timeit(lambda: function(text, pattern), number=number)

def print_results(results: dict) -> None:
    for article_name, article_results in results.items():
        print(f"\n{article_name}")
        print("-" * len(article_name))

        for pattern_type, algorithm_results in article_results.items():
            print(f"\nПідрядок: {pattern_type}")

            for algorithm_name, execution_time in algorithm_results.items():
                print(f"{algorithm_name}: {execution_time:.6f} сек.")

            fastest = min(algorithm_results, key=algorithm_results.get)
            print(f"Найшвидший алгоритм: {fastest}")

def main() -> None:
    article1 = read_text_file("article1.txt")
    article2 = read_text_file("article2.txt")
    patterns = {
        "article1": {
            "existing": "алгоритм",
            "non_existing": "вигаданий_підрядок_якого_немає_12345",
        },
        "article2": {
            "existing": "даних",
            "non_existing": "вигаданий_підрядок_якого_немає_12345",
        },
    }

    algorithms = {
        "Boyer-Moore": boyer_moore_search,
        "KMP": kmp_search,
        "Rabin-Karp": rabin_karp_search,
    }

    articles = {
        "Стаття 1": (article1, patterns["article1"]),
        "Стаття 2": (article2, patterns["article2"]),
    }

    results = {}

    for article_name, (text, article_patterns) in articles.items():
        results[article_name] = {}

        for pattern_type, pattern in article_patterns.items():
            results[article_name][pattern_type] = {}

            for algorithm_name, algorithm_function in algorithms.items():
                execution_time = measure_time(algorithm_function, text, pattern)
                results[article_name][pattern_type][algorithm_name] = execution_time

    print_results(results)

if __name__ == "__main__":
    main()
