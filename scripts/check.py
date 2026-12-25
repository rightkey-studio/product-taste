"""检查规则编号唯一、索引一致、引用和链接有效，并拦下不该公开的内部信息。"""
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
errors, rules = [], {}
for path in sorted((root / "references").glob("*.md")):
    if path.name == "index.md":
        continue
    for block in re.split(r"\n\s*\n", path.read_text("utf-8")):
        match = re.match(r"\*\*(U-\d{3}) · (底线|偏好)\*\*", block.strip())
        if not match:
            continue
        rule, level = match.groups()
        if rule in rules:
            errors.append(f"{rule} 重号：{rules[rule][0]}、{path.name}")
        rules[rule] = (path.name, level)
        for field in ("原因", "来源"):
            if not re.search(rf"^{field}：", block, re.M):
                errors.append(f"{rule} 缺「{field}」")

indexed, section = {}, ""
for line in (root / "references/index.md").read_text("utf-8").splitlines():
    if heading := re.match(r"### .+ · \[(.+?)\]", line):
        section = heading[1]
    if entry := re.match(r"- (★ )?(U-\d{3}) ", line):
        if entry[2] in indexed:
            errors.append(f"{entry[2]} 在索引里重复")
        indexed[entry[2]] = (section, "底线" if entry[1] else "偏好")
for rule in sorted(rules.keys() | indexed.keys()):
    if rules.get(rule) != indexed.get(rule):
        errors.append(f"{rule} 全文 {rules.get(rule)} 与索引 {indexed.get(rule)} 不一致")

for path in [*root.glob("*.md"), *(root / "references").glob("*.md")]:
    if path.name == "local.md":
        continue
    text = path.read_text("utf-8")
    for rule in set(re.findall(r"U-\d{3}", text)) - rules.keys():
        errors.append(f"{path.name} 引用了不存在的 {rule}")
    for link in re.findall(r"\]\(([^)#:]+)\)", text):
        if not (path.parent / link).exists():
            errors.append(f"{path.name} 链接失效：{link}")

# 通用的敏感格式写在这里；项目名、人名写进不入库的 local-words.txt，避免脚本自己泄露。
private = [
    (r"/(?:Users|home)/[\w.-]+", "本机路径"),
    (r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\blocalhost:\d+", "主机地址"),
    (r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}", "邮箱"),
    (r"\b(?:sk-|gh[pousr]_|github_pat_|AKIA|xox[abp]-)[\w-]{12,}|BEGIN [A-Z ]*PRIVATE KEY", "密钥"),
    (r"\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b", "会话 ID"),
]
words = root / "local-words.txt"
if words.exists():
    for line in words.read_text("utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            private.append((line.strip(), "本机词表"))


def git(*args):
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else ""


texts = {}
for name in git("ls-files", "-co", "--exclude-standard").splitlines():
    if (root / name).is_file():
        texts[name] = (root / name).read_text("utf-8", errors="replace")
# 只看标题和正文，署名行里的邮箱不算。
texts["未推送的提交信息"] = re.sub(r"(?m)^Co-Authored-By:.*$", "", git("log", "--format=%B", "@{u}.."))
for name, text in texts.items():
    for number, line in enumerate(text.splitlines(), 1):
        for pattern, kind in private:
            if hit := re.search(pattern, line):
                errors.append(f"{name}:{number} 含内部信息（{kind}）：{hit[0]}")

size = (root / "SKILL.md").stat().st_size
if size > 15_000:
    errors.append(f"SKILL.md 有 {size} 字节，规则全文应放进 references/")
print("\n".join(errors) or f"通过：{len(rules)} 条规则，SKILL.md {size} 字节")
sys.exit(bool(errors))
