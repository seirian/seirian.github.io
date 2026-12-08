#!/usr/bin/env python3
"""Synchronize shared facts from the production portfolio to the simplified version.

Production main is the canonical source for career, skills, professional work,
side project titles/URLs/logos, shared copy. This script only replaces clearly
marked sections in a separate review/simplified HTML file. Design and CSS stay
independent. It cannot modify the production site.
"""
from __future__ import annotations

import argparse
from html import unescape, escape
from pathlib import Path
import re


def match_one(pattern: str, text: str, name: str, flags: int = re.S) -> str:
    matches = list(re.finditer(pattern, text, flags))
    if len(matches) != 1:
        raise ValueError(f"{name}: expected one match, got {len(matches)}")
    return matches[0].group(1)


def text_of(markup: str) -> str:
    # Translate line breaks to spaces before stripping inline formatting.
    plain = re.sub(r"<br\s*/?>", " ", markup, flags=re.I)
    plain = re.sub(r"<[^>]+>", "", plain)
    return re.sub(r"\s+", " ", unescape(plain)).strip()


def xml_text(s: str) -> str:
    return escape(str(s), quote=True)


def extract_projects(main: str) -> list[dict]:
    pattern = (
        r'<article class="project-card [^"]*" id="project-([^"]+)" '
        r'data-kind="([^"]+)" data-search="[^"]*">([\s\S]*?)</article>'
    )
    out = []
    for index, m in enumerate(re.finditer(pattern, main), 1):
        project_id, category, block = m.groups()
        title = text_of(match_one(r'<div class="project-content">[\s\S]*?<h3>(.*?)</h3>', block, "project title"))
        period = text_of(match_one(r'<p class="project-period">(.*?)</p>', block, "period"))
        industry = text_of(match_one(r'<div class="project-top"><span>(.*?)</span>', block, "industry"))
        summary = text_of(match_one(r'<p class="project-summary">(.*?)</p>', block, "summary"))
        role = text_of(match_one(r'<div class="project-role"><span>참여 형태</span><strong>(.*?)</strong>', block, "role"))
        technology = match_one(r'<div class="tech-list full">(.*?)</div>', block, "tech list")
        tech = [text_of(v) for v in re.findall(r"<span>(.*?)</span>", technology, re.S)]
        duties_markup = match_one(r'<div class="details-body"><h4>주요 담당 업무</h4><ul>(.*?)</ul>', block, "tasks")
        tasks = [text_of(v) for v in re.findall(r"<li>(.*?)</li>", duties_markup, re.S)]
        if not title or not period or not tech or not tasks:
            raise ValueError(f"Missing project fields in {project_id}")
        out.append(dict(id=project_id, category=category, industry=industry, title=title,
                        period=period, summary=summary, role=role, tech=tech, tasks=tasks,
                        index=index))
    if len(out) < 12:
        raise ValueError(f"Source professional work list unexpectedly incomplete: {len(out)}")
    if len({p["id"] for p in out}) != len(out):
        raise ValueError("Duplicate professional project ID")
    return out


def render_project(p: dict) -> str:
    keywords = " ".join([
        p["title"], p["industry"], p["summary"], p["role"], p["period"],
        *p["tech"], *p["tasks"],
    ]).lower()
    return f"""
<article class="project-entry" id="project-{xml_text(p['id'])}" data-category="{xml_text(p['category'])}" data-keywords="{xml_text(keywords)}">
  <div class="project-date"><span>{xml_text(p['period'])}</span><small>{xml_text(p['industry'])}</small></div>
  <div class="project-details-area">
    <div class="project-line"><h3>{xml_text(p['title'])}</h3><a class="anchor" href="#project-{xml_text(p['id'])}" aria-label="{xml_text(p['title'])} 링크">#</a></div>
    <p class="project-summary">{xml_text(p['summary'])}</p>
    <p class="project-context"><span>참여</span> {xml_text(p['role'])}</p>
    <p class="project-stack">{xml_text("  ·  ".join(p["tech"]))}</p>
    <details class="project-expand"{' open' if p['index']==1 else ''}>
      <summary>담당 업무 자세히 보기 <span aria-hidden="true">+</span></summary>
      <div class="detail-body"><ul>{''.join("<li>"+xml_text(d)+"</li>" for d in p['tasks'])}</ul></div>
    </details>
  </div>
</article>"""


def extract_side_projects(main: str) -> list[dict]:
    section = main.split('id="side"', 1)[1].split("</section>", 1)[0]
    anchors = re.findall(
        r'<a href="([^"]+)"[^>]*class="side-link">([\s\S]*?)</a>',
        section,
    )
    cards = []
    for url, markup in anchors:
        img = match_one(r'<img src="([^"]+)"', markup, "side logo")
        title = text_of(match_one(r"<h3>(.*?)</h3>", markup, "side title"))
        desc = text_of(match_one(r"<p>(.*?)</p>", markup, "side description"))
        if not url.startswith("https://") or not img.startswith("https://"):
            raise ValueError("Side project URL/logo must use HTTPS")
        cards.append({"url": url, "img": img, "title": title, "desc": desc})
    if len(cards) < 4 or len({p["url"] for p in cards}) != len(cards):
        raise ValueError(f"Missing or duplicate canonical side projects: {len(cards)}")
    return cards


def render_side(cards: list[dict]) -> str:
    parts = []
    for p in cards:
        parts.append(
            '   <a class="side-project" href="' + xml_text(p["url"]) + '" target="_blank" rel="noopener noreferrer">'
            '<img src="' + xml_text(p["img"]) + '" alt="" loading="lazy">'
            '<div><strong>' + xml_text(p["title"]) + '</strong><span>' + xml_text(p["desc"]) + '</span></div>'
            '<span class="arrow">↗</span></a>'
        )
    return '\n  <div class="side-projects">\n' + '\n'.join(parts) + '\n  </div>\n  '


def extract_career(main: str) -> list[tuple[str, str, str]]:
    segment = main.split('<div class="timeline">', 1)[1].split("</section>", 1)[0]
    career = [
        tuple(text_of(v) for v in match)
        for match in re.findall(
            r'<div class="timeline-row"><span>(.*?)</span><div><h3>(.*?)</h3><p>(.*?)</p></div></div>',
            segment,
            re.S,
        )
    ]
    if len(career) < 5:
        raise ValueError(f"Incomplete career timeline: {len(career)}")
    return career


def render_career(items: list[tuple[str, str, str]]) -> str:
    rows = [
        f'<div class="career-row"><time>{xml_text(d)}</time><div><h3>{xml_text(name)}</h3><p>{xml_text(desc)}</p></div></div>'
        for d, name, desc in items
    ]
    return '\n  <div class="timeline">' + "".join(rows) + '</div>\n  '


def extract_skills(main: str) -> list[tuple[str, list[str]]]:
    segment = main.split('<div class="skills-grid">', 1)[1].split("</section>", 1)[0]
    cards = re.findall(r'<article class="skill-panel">([\s\S]*?)</article>', segment)
    out = []
    for c in cards:
        name = text_of(match_one(r'<div class="skill-panel-title">[\s\S]*?<h3>(.*?)</h3>', c, "skill category"))
        skills = [text_of(s) for s in re.findall(r"<span>(.*?)</span>", match_one(r'<div class="skill-tags">(.*?)</div>', c, "skill labels"), re.S)]
        if len(skills) < 4:
            raise ValueError("Incomplete skills: " + name)
        out.append((name, skills))
    if len(out) < 4:
        raise ValueError("Skills section unexpectedly incomplete")
    return out


def render_skills(items: list[tuple[str, list[str]]]) -> str:
    labels = {"Backend & Framework":"Backend", "Database & Integration":"Database",
              "Infra & DevOps":"Infrastructure", "Operations & Tools":"Operations"}
    return '\n  <dl class="skills">\n' + "\n".join(
        "   <dt>"+xml_text(labels.get(name,name))+"</dt><dd>"+xml_text(", ".join(skills))+"</dd>"
        for name, skills in items
    ) + "\n  </dl>\n  "


def replace_section(html: str, section: str, replacement: str) -> str:
    begin = f"<!-- SYNC:{section}:BEGIN -->"
    end = f"<!-- SYNC:{section}:END -->"
    if html.count(begin) != 1 or html.count(end) != 1:
        raise ValueError(f"Missing or duplicated protected review markers: {section}")
    start = html.index(begin) + len(begin)
    finish = html.index(end)
    if finish <= start:
        raise ValueError(f"Inverted source markers: {section}")
    return html[:start] + replacement + html[finish:]


def synchronize(main: str, review: str) -> str:
    hero = text_of(match_one(r'<p class="hero-description">(.*?)</p>', main, "main introduction"))
    collaboration = text_of(match_one(
        r'<article><span>03 / COLLABORATION</span>[\s\S]*?<p>(.*?)</p></article>', main, "collaboration"
    ))
    side_intro = text_of(match_one(
        r'<div class="side-heading">[\s\S]*?<h2 id="side-heading">[\s\S]*?</h2></div><p>(.*?)</p></div>',
        main,"side intro"
    ))
    ai_copy = text_of(match_one(
        r'<div class="ai-development-note"[\s\S]*?<p>(.*?)</p>', main, "AI-assisted development description"
    ))
    contact = text_of(match_one(
        r'<section class="contact-section" id="contact"[\s\S]*?<h2>(.*?)</h2>',main,"contact heading"
    ))
    professional = extract_projects(main)
    side_cards = extract_side_projects(main)
    career = extract_career(main)
    skills = extract_skills(main)
    replacements = {
        "HERO": '<p class="lead">'+xml_text(hero)+'</p>',
        "COLLABORATION": '<p>'+xml_text(collaboration)+'</p>',
        "SIDE-INTRO": '<p class="section-intro">'+xml_text(side_intro)+'</p>',
        "AI-ASSISTED": '<p class="section-intro">AI 개발 도구 Codex를 활용한 개인 프로젝트입니다. '+xml_text(ai_copy)+'</p>',
        "SIDE-PROJECTS": render_side(side_cards),
        "CONTACT": '<h2>'+xml_text(contact)+'</h2>',
        "WORK": '\n  <div class="project-list">\n'+"\n".join(map(render_project,professional))+'\n  </div>\n  ',
        "CAREER": render_career(career),
        "SKILLS": render_skills(skills),
    }
    for name, body in replacements.items():
        review = replace_section(review, name, body)
    # The list count is a small piece of metadata outside the protected region.
    review, n_a = re.subn(r'(<p id="visible-count"[^>]*>)[0-9]+개',lambda m:m[1]+str(len(professional))+'개',review)
    review, n_b = re.subn(r'(<span class="count">총 )[0-9]+개',lambda m:m[1]+str(len(professional))+'개',review)
    review, n_c = re.subn(r'(<p class="fact-value">)[0-9]+개 프로젝트',lambda m:m[1]+str(len(professional))+'개 프로젝트',review)
    if (n_a,n_b,n_c)!=(1,1,1):
        raise ValueError(f"Review project count markers changed {(n_a,n_b,n_c)}")
    if '<meta name="robots" content="noindex,nofollow,noarchive">' not in review:
        raise ValueError("Review must remain noindex")
    if review.count('class="side-project"') != len(side_cards):
        raise ValueError("Side project count mismatch")
    if review.count('class="project-entry"') != len(professional):
        raise ValueError("Professional project count mismatch")
    if 'href="https://yeop.net/"' not in review:
        raise ValueError("Review link back to production is missing")
    return review


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--main",required=True,type=Path)
    parser.add_argument("--review",required=True,type=Path)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    source = args.main.read_text(encoding="utf-8")
    review = args.review.read_text(encoding="utf-8")
    updated = synchronize(source, review)
    changes = updated != review
    if args.check:
        if changes:
            raise SystemExit("Simplified portfolio is out of sync with production source.")
    elif changes:
        args.review.write_text(updated,encoding="utf-8")
    print(f"Simplified source synchronized: changes={changes} professional={len(extract_projects(source))} side={len(extract_side_projects(source))}")


if __name__ == "__main__":
    main()
