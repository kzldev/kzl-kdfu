import re

def extract(path, fname):
    s = open(path).read()
    i = s.index("function " + fname)
    depth = 0
    started = False
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1; started = True
        elif s[j] == "}":
            depth -= 1
            if started and depth == 0:
                return s[i:j+1]
    return s[i:i+400]

def norm(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    t = re.sub(r"//[^\n]*", "", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()

REF = "docs/REFERENCE-index.html"
NEW = "index.html"

print("=== so sanh logic loader (reference vs KZL) ===")
for fn in ["is32BitIOS", "getMajorVersion", "loadExploit"]:
    a = norm(extract(REF, fn))
    b = norm(extract(NEW, fn))
    print("  %-18s %s" % (fn, "IDENTICAL" if a == b else "DIFF"))
    if a != b:
        print("     ref:", a)
        print("     new:", b)

print()
print("=== startKdfu: doi chieu tung phan ===")
a = norm(extract(REF, "startKdfu"))
b = norm(extract(NEW, "startKdfu"))
checks = [
    ("khoa nut truoc khi goi", "btn.disabled = true;"),
    ("nhanh >= 2 nhanh", "100"),
    ("currentVer === 7", "if (currentVer === 7)"),
    ("goi start()", "start();"),
    ("goi run()", "run();"),
    ("bao loi thieu ham", "btn.innerText"),
]
for label, needle in checks:
    print("  %-24s ref=%-5s kzl=%s" % (label, needle in a, needle in b))
print("  ref chu:", re.findall(r"btn.innerText = '([^']+)'", a))
print("  kzl chu:", re.findall(r"btn.innerHTML = t\('([^']+)'\)", b))

print()
print("=== ES5 safety cua inline JS ===")
s = open(NEW).read()
js = s.split("<script>")[1].split("</script>")[0]
bad = []
for pat, name in [(r"\blet\s", "let"), (r"\bconst\s", "const"), (r"=>", "arrow function"),
                  (r"[\x60]", "template literal"), (r"\bclass\s", "class"),
                  (r"\.includes\(", "String.includes"), (r"\.startsWith\(", "String.startsWith"),
                  (r"\bObject\.assign\b", "Object.assign"), (r"\bPromise\b", "Promise")]:
    if re.search(pat, js):
        bad.append(name)
print("  ES5-safe:", "YES" if not bad else "NO -> " + ", ".join(bad))
print("  inline JS:", len(js), "bytes")
print("  CSS path :", re.findall(r'<link rel="stylesheet" href="([^"]+)"', s))
print("  exploits :", re.findall(r'script.src = "([^"]+)"', s))
