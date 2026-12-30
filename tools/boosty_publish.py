#!/usr/bin/env python3
"""
Reusable Boosty publisher via logged-in Chrome (`bsk` CLI, profile laptev106 / a8eb6921).

Usage examples:
  # Fill draft and pause for manual review (safe default)
  py tools/boosty_publish.py --title "Заголовок" --body-file post.txt --image poster.jpg --tags "fallout 2,патчи,моды"

  # Publish immediately as free open post with comments enabled, mark AI art if requested, and verify anonymously
  py tools/boosty_publish.py --title "Заголовок" --body-file post.txt --image poster.jpg --tags "fallout 2,патчи" --ai-content --publish --verify-public --keep-open
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

DEFAULT_BLOG = "fallout2ultimate"
DEFAULT_BROWSER = "a8eb6921"
BANNED_DASHES = ("\u2014", "\u2013")  # — and –
BANNED_SLOP = (
    "в итоге", "чтобы было понятно", "на самом деле", "таким образом",
    "в сухом остатке", "более того", "следует отметить", "важно понимать",
    "давай начистоту", "если честно", "разложу по полочкам", "ключевой рычаг",
    "точка роста", "экосистема", "синергия", "парадигма", "короткий ответ:",
)


def make_env():
    env = os.environ.copy()
    env.setdefault("BSK_AUTO_START", "0")
    return env


def run_bsk(*args, timeout=90, env=None, allow_fail=False):
    cmd = ["bsk", *args]
    r = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env or make_env(),
    )
    if r.returncode != 0 and not allow_fail:
        raise RuntimeError(f"bsk {' '.join(args[:4])} failed ({r.returncode}):\n{r.stderr or r.stdout}")
    return r.returncode, r.stdout, r.stderr


def ensure_daemon(env):
    rc, out, _ = run_bsk("status", "--json", env=env, allow_fail=True)
    if rc == 0 and '"pid"' in out:
        return json.loads(out)
    raise RuntimeError(
        "bsk daemon is not running. Start `bsk daemon start --foreground` as a persistent daemon task "
        "and keep BSK_AUTO_START=0 (Windows Job Object does not allow detached breakaway)."
    )


def sync(session_id, env):
    _, out, _ = run_bsk("cooperate", "sync", "--session", session_id, env=env)
    data = json.loads(out)
    cid = data["context_id"]
    oid = data.get("observation_id") or data.get("observation", {}).get("observation_id")
    obs_text = data.get("observation", {}).get("text", "")
    return cid, oid, obs_text


def eval_js(session_id, js, env):
    cid, oid, _ = sync(session_id, env)
    _, out, _ = run_bsk(
        "evaluate", js, "--session", session_id, "--context", cid, "--observation", oid, env=env
    )
    out = out.strip()
    try:
        return json.loads(out)
    except Exception:
        return out


def find_ref(obs_text, pattern):
    for line in obs_text.splitlines():
        m = re.search(r"(@e\d+)\s+" + pattern, line)
        if m:
            return m.group(1), line.strip()
    return None, None


def lint_russian(title, body, strict=True):
    full = f"{title}\n{body}"
    errors = []
    for ch in BANNED_DASHES:
        if ch in full:
            errors.append(f"Forbidden dash {repr(ch)} found in outgoing text.")
    low = full.lower()
    for phrase in BANNED_SLOP:
        if phrase in low:
            errors.append(f"AI-slop phrase found: '{phrase}'")
    if errors:
        msg = "Anti-slop check failed:\n  - " + "\n  - ".join(errors)
        if strict:
            raise SystemExit(msg)
        print("WARN:", msg, file=sys.stderr)


def check_public_api(blog, post_id):
    url = f"https://api.boosty.to/v1/blog/{blog}/post/{post_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return {
        "status": resp.status,
        "id": data.get("id"),
        "title": data.get("title"),
        "hasAccess": data.get("hasAccess"),
        "price": data.get("price"),
        "isCommentsDenied": data.get("isCommentsDenied"),
        "isPublished": data.get("isPublished"),
        "int_id": data.get("int_id"),
        "url": f"https://boosty.to/{blog}/posts/{post_id}",
    }


def main():
    ap = argparse.ArgumentParser(description="Create and optionally publish a Boosty post via bsk.")
    ap.add_argument("--blog", default=DEFAULT_BLOG)
    ap.add_argument("--browser", default=DEFAULT_BROWSER)
    ap.add_argument("--session", default="", help="Reuse existing bsk session ID instead of starting a new one")
    ap.add_argument("--title", required=True)
    ap.add_argument("--body-file", required=True)
    ap.add_argument("--image", default="", help="Optional path to JPEG/PNG image to upload into post body")
    ap.add_argument("--tags", default="", help="Comma-separated tags (max 10)")
    ap.add_argument("--ai-content", action="store_true", help="Toggle 'ИИ-контент' switch")
    ap.add_argument("--allow-slop", action="store_true", help="Warn instead of failing anti-slop lint")
    ap.add_argument("--publish", action="store_true", help="Click Publish; otherwise stop as filled draft")
    ap.add_argument("--verify-public", action="store_true", help="Check published post via anonymous Boosty API")
    ap.add_argument("--skip-nav", action="store_true", help="Use currently open /new-post tab without navigating again")
    ap.add_argument("--keep-open", action="store_true", help="Do not stop the bsk session at exit")
    args = ap.parse_args()

    body = Path(args.body_file).read_text(encoding="utf-8").strip()
    lint_russian(args.title, body, strict=not args.allow_slop)

    image_path = None
    if args.image:
        image_path = Path(args.image).resolve(strict=True)

    env = make_env()
    ensure_daemon(env)

    sid = args.session
    created_session = False
    if not sid:
        _, out, _ = run_bsk("session", "start", "--browser", args.browser, "--json", env=env)
        sid = json.loads(out)["session_id"]
        created_session = True
    print(f"SESSION={sid}")

    try:
        new_url = f"https://boosty.to/{args.blog}/new-post"
        if not args.skip_nav:
            rc, out, err = run_bsk("navigate", new_url, "--session", sid, env=env, allow_fail=True)
            if rc != 0:
                combined = err or out
                m_dlg = re.search(r'"id":\s*"([^"]+)"', combined)
                m_op = re.search(r'"operation_id":\s*"([^"]+)"', combined)
                if "dialog_pending" in combined and m_dlg and m_op:
                    run_bsk("dialog", "accept", m_dlg.group(1), "--session", sid, "--json", env=env)
                    run_bsk("operation", "await", m_op.group(1), "--session", sid, "--json", env=env)
                else:
                    raise RuntimeError(f"bsk navigate failed ({rc}):\n{combined}")
        time.sleep(3)

        # 0. Clear any restored localStorage draft inside Editor.js before inserting fresh content
        cleared = eval_js(sid, """(async () => {
          const codex = document.querySelector('.codex-editor');
          let cur = codex, ed = null;
          while (cur && !ed) {
            for (const k of Object.keys(cur).filter(k => k.startsWith('__reactFiber') || k.startsWith('__reactProps'))) {
              let f = cur[k];
              for (let d = 0; d < 25 && f; d++) {
                const m = f.memoizedProps || f.pendingProps;
                if (m && m.editor && m.editor.blocks) { ed = m.editor; break; }
                let s = f.memoizedState;
                for (let sd = 0; sd < 15 && s; sd++) {
                  const v = s.memoizedState;
                  if (v && typeof v === 'object') {
                    if (v.current && v.current.blocks && typeof v.current.blocks.clear === 'function') { ed = v.current; break; }
                    if (v.blocks && typeof v.blocks.clear === 'function') { ed = v; break; }
                  }
                  s = s.next;
                }
                if (ed) break;
                f = f.return;
              }
            }
            cur = cur.parentElement;
          }
          if (ed && ed.blocks.getBlocksCount() > 0) {
            const had = ed.blocks.getBlocksCount();
            const imgs = document.querySelectorAll('.codex-editor__redactor figure img').length;
            if (imgs > 0 || (document.querySelector('.codex-editor__redactor')?.innerText || '').trim().length > 0) {
              await ed.blocks.clear();
              await new Promise(r => setTimeout(r, 300));
              return {cleared: true, had, hadImgs: imgs};
            }
          }
          return {cleared: false};
        })()""", env)
        if isinstance(cleared, dict) and cleared.get("cleared"):
            print("DRAFT_CLEARED:", cleared)

        # 1. Fill title via React native setter
        title_js = f"""(() => {{
          const el = document.querySelector('input[placeholder*="заголовок"], textarea[placeholder*="заголовок"]');
          if (!el) return {{ok: false, err: 'title input not found'}};
          const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
          const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
          el.focus();
          setter.call(el, {json.dumps(args.title, ensure_ascii=False)});
          el.dispatchEvent(new Event('input', {{bubbles: true}}));
          el.dispatchEvent(new Event('change', {{bubbles: true}}));
          return {{ok: true, val: el.value}};
        }})()"""
        print("TITLE:", eval_js(sid, title_js, env))

        # 2. Upload image using the visible 'ФОТО' trigger (NOT the teaser cover input)
        if image_path:
            cid, oid, obs = sync(sid, env)
            photo_ref, photo_line = find_ref(obs, r'button\s+"ФОТО"')
            if not photo_ref:
                raise RuntimeError("Could not find 'ФОТО' button in Boosty editor.")
            print(f"PHOTO_REF={photo_ref} ({photo_line})")
            rc, uout, uerr = run_bsk(
                "upload", photo_ref, "--file", str(image_path),
                "--session", sid, "--context", cid, "--observation", oid,
                env=env, timeout=120, allow_fail=True,
            )
            print("UPLOAD_RC:", rc, (uout or uerr).strip()[:300])
            # Wait for Boosty image processing
            img_ok = False
            for attempt in range(15):
                time.sleep(2)
                cnt = eval_js(sid, "document.querySelectorAll('.codex-editor img, [class*=\"ImageBlock\"] img, [class*=\"PostEditor\"] img, figure img').length", env)
                if isinstance(cnt, int) and cnt >= 1:
                    img_ok = True
                    print(f"IMAGE_RENDERED count={cnt} after {(attempt+1)*2}s")
                    break
            if not img_ok:
                print("WARN: Could not confirm image inside editor DOM yet — check screenshot/HTML!")

        # 3. Insert body text into Editor.js paragraph blocks cleanly (preserve single newlines inside sections)
        body_text = re.sub(r"\r\n", "\n", body).strip()

        body_js = f"""(async () => {{
          const rawText = {json.dumps(body_text, ensure_ascii=False)};
          const mainEd = [...document.querySelectorAll('.ce-paragraph.cdx-block')].find(
            e => (e.getAttribute('data-placeholder') || '').includes('писать ваш пост')
          ) || document.querySelector('.codex-editor .ce-paragraph.cdx-block');
          if (!mainEd) return {{ok: false, err: 'editor paragraph not found'}};
          const holder = mainEd.closest('.codex-editor__redactor');
          if (!holder) return {{ok: false, err: 'redactor not found'}};
          mainEd.focus();
          const dt = new DataTransfer();
          dt.setData('text/plain', rawText);
          const pasteEvt = new ClipboardEvent('paste', {{bubbles: true, cancelable: true, clipboardData: dt}});
          mainEd.dispatchEvent(pasteEvt);
          await new Promise(r => setTimeout(r, 600));
          let count = holder.querySelectorAll('.ce-paragraph.cdx-block').length;
          let txtLen = holder.innerText.trim().length;
          if (txtLen < Math.min(40, rawText.length)) {{
            mainEd.focus();
            document.execCommand('selectAll', false, null);
            document.execCommand('insertText', false, rawText);
            mainEd.dispatchEvent(new Event('input', {{bubbles: true}}));
            await new Promise(r => setTimeout(r, 400));
            count = holder.querySelectorAll('.ce-paragraph.cdx-block').length;
            txtLen = holder.innerText.trim().length;
          }}
          return {{ok: true, paragraphs: count, textLen: txtLen, preview: holder.innerText.trim().slice(0, 120)}};
        }})()"""
        print("BODY:", eval_js(sid, body_js, env))

        # 4. Tags
        tags = [t.strip() for t in args.tags.split(",") if t.strip()][:10]
        if tags:
            cid, oid, obs = sync(sid, env)
            tag_ref, _ = find_ref(obs, r'textbox\s+"Вводите теги')
            if tag_ref:
                for tag in tags:
                    cid, oid, _ = sync(sid, env)
                    run_bsk("fill", tag_ref, "--value", tag, "--session", sid, "--context", cid, "--observation", oid, env=env)
                    cid, oid, _ = sync(sid, env)
                    run_bsk("press", "Enter", "--ref", tag_ref, "--session", sid, "--context", cid, "--observation", oid, env=env)
                    time.sleep(0.25)
                print("TAGS_ADDED:", tags)
            else:
                print("WARN: Tag input not found")

        # 5. Switch access to "Открыт для всех" (value="open") in ALL responsive radio groups — Boosty defaults to paid!
        access_res = eval_js(sid, """(() => {
          const radios = [...document.querySelectorAll('input[type="radio"][value="open"]')];
          if (!radios.length) return {ok: false, err: 'open radio not found'};
          radios.forEach(r => {
            if (!r.checked) {
              r.click();
              const lbl = r.closest('label') || r.parentElement;
              if (!r.checked && lbl) lbl.click();
            }
          });
          return {ok: radios.every(r => r.checked), checkedCount: radios.filter(r => r.checked).length, total: radios.length};
        })()""", env)
        print("ACCESS_OPEN:", access_res)
        if not access_res or not access_res.get("ok"):
            # Fallback via bsk click
            cid, oid, obs = sync(sid, env)
            open_ref, _ = find_ref(obs, r'radio\s+"Открыт для всех"')
            if open_ref:
                run_bsk("click", open_ref, "--session", sid, "--context", cid, "--observation", oid, env=env)
                time.sleep(0.5)
            cid, oid, obs = sync(sid, env)
            _, line = find_ref(obs, r'radio\s+"Открыт для всех"')
            print("ACCESS_OPEN_FALLBACK:", line)

        # 6. Verify comments are NOT disabled
        cid, oid, obs = sync(sid, env)
        _, comm_line = find_ref(obs, r'switch\s+"Выключить комментарии"')
        print("COMMENTS_SWITCH:", comm_line)
        if comm_line and "[checked]" in comm_line:
            comm_ref, _ = find_ref(obs, r'switch\s+"Выключить комментарии"')
            run_bsk("click", comm_ref, "--session", sid, "--context", cid, "--observation", oid, env=env)
            print("COMMENTS_SWITCH: unchecked to enable comments")

        # 7. Optional AI-content flag
        if args.ai_content:
            cid, oid, obs = sync(sid, env)
            ai_ref, ai_line = find_ref(obs, r'switch\s+"ИИ-контент"')
            if ai_ref and "[unchecked]" in ai_line:
                run_bsk("click", ai_ref, "--session", sid, "--context", cid, "--observation", oid, env=env)
                print("AI_CONTENT: enabled")

        # 8. Double-check access before publishing
        state = eval_js(sid, """(() => {
          const openChecked = [...document.querySelectorAll('input[type="radio"][value="open"]')].some(r => r.checked);
          const paidChecked = [...document.querySelectorAll('input[type="radio"][value="onlyPrice"]')].some(r => r.checked);
          const title = (document.querySelector('input[placeholder*="заголовок"], textarea[placeholder*="заголовок"]')?.value || '');
          const bodyLen = (document.querySelector('.codex-editor__redactor')?.innerText || '').trim().length;
          const imgCount = document.querySelectorAll('.codex-editor img, [class*="ImageBlock"] img, figure img').length;
          return {openChecked, paidChecked, title, bodyLen, imgCount, url: location.href};
        })()""", env)
        print("PRE_PUBLISH_STATE:", json.dumps(state, ensure_ascii=False))

        if not state.get("openChecked") or state.get("paidChecked"):
            raise RuntimeError(f"SAFETY STOP: Post is NOT set to 'Открыт для всех'! state={state}")
        if not state.get("title") or state.get("bodyLen", 0) < 20:
            raise RuntimeError(f"SAFETY STOP: Title or body missing! state={state}")

        if not args.publish:
            print("DRAFT_READY: Stopping before Publish (--publish not specified).")
            return

        # 9. Click "ОПУБЛИКОВАТЬ ПОСТ"
        cid, oid, obs = sync(sid, env)
        pub_ref, pub_line = find_ref(obs, r'button\s+"ОПУБЛИКОВАТЬ ПОСТ"')
        if not pub_ref:
            raise RuntimeError("Could not find 'ОПУБЛИКОВАТЬ ПОСТ' button!")
        run_bsk("click", pub_ref, "--session", sid, "--context", cid, "--observation", oid, env=env)
        print(f"CLICKED_PUBLISH ({pub_ref})")

        post_id = None
        for _ in range(15):
            time.sleep(2)
            url = eval_js(sid, "location.href", env)
            if isinstance(url, str):
                m = re.search(r"/posts/([0-9a-f-]{36})", url)
                if m:
                    post_id = m.group(1)
                    break
                if url.rstrip("/").endswith(f"/{args.blog}"):
                    break
        final_url = eval_js(sid, "location.href", env)
        print("FINAL_URL:", final_url)

        if not post_id and isinstance(final_url, str) and final_url.rstrip("/").endswith(f"/{args.blog}"):
            # Grab newest post link from blog feed
            time.sleep(2)
            href = eval_js(sid, f"""(() => {{
              const a = [...document.querySelectorAll('a[href*="/{args.blog}/posts/"]')].find(x => x.innerText.includes({json.dumps(args.title[:20], ensure_ascii=False)}));
              return a ? a.href : '';
            }})()""", env)
            m = re.search(r"/posts/([0-9a-f-]{36})", href or "")
            if m:
                post_id = m.group(1)

        if args.verify_public and post_id:
            ver = check_public_api(args.blog, post_id)
            print("PUBLIC_API_VERIFY:", json.dumps(ver, ensure_ascii=False))
            run_bsk("navigate", ver["url"], "--session", sid, env=env)
        elif post_id:
            print(f"POST_URL=https://boosty.to/{args.blog}/posts/{post_id}")
    finally:
        if created_session and not args.keep_open:
            run_bsk("session", "stop", sid, env=env, allow_fail=True)


if __name__ == "__main__":
    main()
