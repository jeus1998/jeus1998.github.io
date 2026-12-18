#!/usr/bin/env python3
"""Import BaekjoonHub README/Java pairs as Jekyll posts and browser data."""
from __future__ import annotations
import json, re, subprocess, tempfile, urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path
OWNER, REPO, BRANCH = "jeus1998", "coding-test", "main"
ROOT = Path(__file__).resolve().parents[1]
POSTS, CATEGORIES, DATA = ROOT / "_posts", ROOT / "_blog_categories", ROOT / "assets/data/coding-test-files.json"
KST = timezone(timedelta(hours=9))

def git(repo, *args):
    return subprocess.check_output(["git", "--literal-pathspecs", "-C", repo, *args], timeout=120).decode("utf-8")

def submission_history(repo, rp, sp, folder, day, clock):
    """Use original submissions for creation and actual file edits for revisions."""
    history = git(repo, "log", "--format=%H %ct", "--", rp, sp).splitlines()
    first_commit = datetime.fromtimestamp(int(history[-1].split()[1]), KST)
    if len(history) < 2:
        return day or first_commit.strftime("%Y-%m-%d"), clock, ""
    first = git(repo, "log", "--diff-filter=A", "--format=%H", "--", rp).splitlines()[-1]
    original = git(repo, "show", f"{first}:{rp}")
    first_day, first_clock = info(original, folder)[3:5]
    first_day = first_day or first_commit.strftime("%Y-%m-%d")
    latest_sha, timestamp = history[0].split()
    changed = datetime.fromtimestamp(int(timestamp), KST).strftime("%Y-%m-%d %H:%M:%S")
    # A new submission has its own timestamp. A code-only edit keeps the
    # old README timestamp, so use the commit time for that edit instead.
    if clock and first != latest_sha:
        previous_sha = history[1].split()[0]
        if git(repo, "ls-tree", previous_sha, "--", rp):
            previous = git(repo, "show", f"{previous_sha}:{rp}")
            if info(previous, folder)[3:5] != (day, clock):
                changed = f"{day} {clock}"
    return first_day, first_clock, changed

def redact(text):
    text = re.sub(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", "[REDACTED PRIVATE KEY]", text, flags=re.S)
    text = re.sub(r"\b(?:AKIA|ASIA|AIDA|AROA|ANPA|ANVA|AGPA)[A-Z0-9]{16}\b", "[REDACTED AWS ACCESS KEY]", text)
    text = re.sub(r"""(?im)(aws[_ -]?secret[_ -]?access[_ -]?key|secret[_ -]?access[_ -]?key|client[_ -]?secret|access[_ -]?token|api[_ -]?key|password|passwd|token)(\s*[:=]\s*)(?:"[^"]*"|'[^']*'|[^\s,;]+)""", r"\1\2[REDACTED]", text)
    return re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b", "[REDACTED GITHUB TOKEN]", text)

def info(readme, folder):
    m = re.search(r"^#\s+\[([^]]+)\]\s+(.+?)\s+-\s+(\d+)\s*$", readme, re.M)
    level,title,number=(m.group(1).strip(),m.group(2).strip(),m.group(3)) if m else ("풀이",Path(folder).name,re.search(r"(\d+)",folder).group(1))
    d = re.search(r"### 제출 일자\s*\n\s*(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일(?:\s+(\d{1,2}):(\d{2}):(\d{2}))?", readme)
    day=f"{d.group(1)}-{int(d.group(2)):02d}-{int(d.group(3)):02d}" if d else ""
    published_at = f"{int(d.group(4)):02d}:{d.group(5)}:{d.group(6)}" if d and d.group(4) else ""
    platform="프로그래머스" if folder.startswith("프로그래머스/") else "백준"
    u=re.search(r"\[문제 링크\]\(([^)]+)\)",readme)
    return title,number,level,day,published_at,platform,u.group(1) if u else ""

def main():
    with tempfile.TemporaryDirectory() as repo:
        subprocess.run(["git", "clone", "--bare", "--single-branch", "--branch", BRANCH,
                        f"https://github.com/{OWNER}/{REPO}.git", repo], check=True, timeout=180)
        sync(repo)


def sync(repo):
    POSTS.mkdir(exist_ok=True); CATEGORIES.mkdir(exist_ok=True); DATA.parent.mkdir(parents=True,exist_ok=True)
    files=set(git(repo,"ls-tree","-r","--name-only","-z","HEAD").split("\0"))
    folders=sorted({p.rsplit("/",1)[0] for p in files if p.endswith("/README.md")})
    problems,written=[],set()
    for folder in folders:
        rp=folder+"/README.md"
        java=sorted(p for p in files if p.startswith(folder+"/") and p.endswith(".java"))
        if not java: continue
        sp=java[0]; readme,source=redact(git(repo,"show",f"HEAD:{rp}")),redact(git(repo,"show",f"HEAD:{sp}"))
        title,number,level,day,published_at,platform,problem_url=info(readme,folder)
        day,published_at,modified=submission_history(repo,rp,sp,folder,day,published_at)
        pid=f"{'programmers' if platform=='프로그래머스' else 'boj'}-{number}"
        cat="프로그래머스" if platform=="프로그래머스" else "백준"
        post=POSTS/f"{day}-coding-test-{pid}.md"
        folder_url="https://github.com/jeus1998/coding-test/tree/main/"+urllib.parse.quote(folder,safe="/")
        source_url="https://github.com/jeus1998/coding-test/blob/main/"+urllib.parse.quote(sp,safe="/")
        summary=re.sub(r"(?s)^#.*?\n\s*### 성능 요약.*?(?=### 문제 설명|### 입력 형식|### 입력\b)","",readme).strip()
        fence=chr(96)*3
        body=(f"이 글은 [jeus1998/coding-test]({folder_url}) 저장소의 풀이를 자동으로 가져온 기록입니다. "
              f"원본은 [Java 파일]({source_url})에서 확인할 수 있습니다.\n\n"
              f"## 문제\n\n{summary}\n\n## 풀이 코드\n\n{fence}java\n{source.rstrip()}\n{fence}\n")
        front=["---","layout: post",f"title: {json.dumps(title+' - '+number,ensure_ascii=False)}",
               f"date: {day} {published_at or '00:00:00'} +0900", f"permalink: /coding-test/posts/{pid}/",
               *([] if published_at else ["date_only: true"]),
               *([f"last_modified_at: {modified} +0900"] if modified else []),
               f"categories: [{json.dumps('코딩테스트',ensure_ascii=False)}, {json.dumps(cat,ensure_ascii=False)}]",
               f"tags: [{json.dumps(platform,ensure_ascii=False)}, {json.dumps(level,ensure_ascii=False)}]",
               f"description: {json.dumps(platform+' '+number+'번 문제 풀이 ('+level+')',ensure_ascii=False)}",
               f"coding_test_id: {json.dumps(pid)}","---",""]
        post.write_text("\n".join(front)+body,encoding="utf-8"); written.add(post)
        slug=cat.replace(" ","-")
        post_url=f"/coding-test/posts/{pid}/"
        problems.append({"id":pid,"title":title,"number":number,"platform":platform,"level":level,"date":day,
          "submitted_at":published_at,
          **({"modified_at":modified} if modified else {}),
          "path":folder,"readme_path":rp,"source_path":sp,"source":source,"readme":readme,
          "problem_url":problem_url,"github_url":folder_url,"source_url":source_url,"post_url":post_url})
    if not problems: raise RuntimeError("No README/Java problem pairs found; refusing to delete generated posts")
    for p in POSTS.glob("*-coding-test-*.md"):
        if p not in written: p.unlink()
    updated_at=git(repo,"log","-1","--format=%cI").strip()
    DATA.write_text(json.dumps({"repository":f"{OWNER}/{REPO}","updated_at":updated_at,
      "problems":sorted(problems,key=lambda p:(p["date"],p["submitted_at"],p["platform"],p["number"]),reverse=True)},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    category_metadata = (
        ("코딩테스트", "coding-test", None, 1),
        ("백준", "boj", "코딩테스트", 0),
        ("프로그래머스", "programmers", "코딩테스트", 1),
    )
    for title,slug,parent,order in category_metadata:
        parent_line = f"parent: {json.dumps(parent,ensure_ascii=False)}\n" if parent else ""
        (CATEGORIES/f"{slug}.md").write_text("---\nlayout: category\n"+f"title: {json.dumps(title,ensure_ascii=False)}\nslug: {slug}\n"+
          f"description: {json.dumps('coding-test 저장소에서 자동으로 동기화한 문제 풀이입니다.',ensure_ascii=False)}\n"+
          f"notion_order: {order}\n"+parent_line+"---\n",encoding="utf-8")
    print(f"Synced {len(problems)} coding-test problems.")

if __name__=="__main__": main()
