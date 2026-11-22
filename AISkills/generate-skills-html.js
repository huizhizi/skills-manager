const fs = require('fs');
const path = require('path');

// ========== 配置区 ==========
const SKILLS_DIR = __dirname;
const OUTPUT_FILE = path.join(SKILLS_DIR, 'skills.html');

// 分类排序优先级
const CATEGORY_ORDER = ['内容运营', '视觉设计', '工具'];

// 尝试从 frontmatter metadata.category 读取分类
// 如未定义或为 "其他"，则归入默认分类
const DEFAULT_CATEGORY = '其他';

// 固定分类映射（目录名 → 分类）
// 仅用于 metadata.category 为空或 "其他" 时兜底
const DIR_CATEGORY_FALLBACK = {
  'topic-planner': '内容运营',
  'writing-assistant': '内容运营',
  'xiaohongshu-redraft': '内容运营',
  'article-triple-review': '内容运营',
  'baokuan-article-analysis-main': '内容运营',
  'xhs-hotnotes': '内容运营',
  'global-content-search': '内容运营',
  'gzh-explosive-content-detector': '内容运营',
  'baokuan-article-analysis': '内容运营',
  'baoyu-xhs-images': '视觉设计',
  'space-layout-main': '视觉设计',
  'frontend-design': '视觉设计',
  'skill-builder': '工具',
  'update-config': '工具',
  'prd-writer': '工具',
};

// 中文描述映射（优先使用）
// 确保 skills.html 中所有描述均为中文；新增 Skill 也应在此补充中文描述
const DESC_MAP = {
  'article-triple-review': '公众号文章审校工具。对文章进行系统性质控，依次完成内容审校、语言审校、主编严审，确保文章质量。',
  'baokuan-article-analysis-main': '公众号爆款文章分析工具。分析指定赛道或关键词下的爆款文章，提取标题规律、写作风格和爆款原因。',
  'baokuan-article-analysis': '公众号赛道级爆款分析工具。多关键词聚合、去重排名、生成HTML报告，提取标题规律、写作风格和爆款原因。',
  'baoyu-xhs-images': '小红书配图生成工具。支持11种视觉风格和8种版式，将内容拆分为1-10张漫画风图片。',
  'frontend-design': '前端界面设计工具。可生成网页、组件、落地页等高设计质量的代码和UI。',
  'global-content-search': '全域内容搜索工具。支持小红书/B站/抖音关键词搜索、笔记/视频详情、评论和博主作品监控。',
  'gzh-explosive-content-detector': '公众号爆款文章探测工具。按「低粉高阅读、阅读靠前」等维度筛选爆款，提供Markdown卡片+HTML双形态展示。',
  'prd-writer': 'PRD文档写作助手。帮助快速生成产品需求文档，支持结构化输出和逻辑梳理。',
  'skill-builder': '自定义技能构建工具。引导你从头创建新的自定义 Skill（SKILL.md 格式）。',
  'space-layout-main': '微信公众号排版工具。将文章转换为适合微信公众号的HTML布局，支持三种设计风格。',
  'topic-planner': '公众号选题策划助手。根据网页链接、飞书文档或文字内容，生成5个契合公众号定位的选题。',
  'update-config': 'Claude Code 配置工具。用于修改设置、安装钩子、管理权限等 Claude Code 自身配置。',
  'writing-assistant': '文章写作助手。提供写作思路、结构和文案支持，帮助快速完成公众号文章初稿。',
  'xhs-hotnotes': '小红书热门笔记搜索工具。基于关键词搜索爆款笔记，三维评分排序，支持HTML报告生成和定时订阅推送。',
  'xiaohongshu-redraft': '小红书笔记改写工具。将公众号文章改写为适配小红书风格的标题、正文和话题标签。',
};

// ========== YAML / Frontmatter 解析 ==========

function parseFrontmatter(content) {
  // 处理 Windows (\r\n) 和 Unix (\n) 换行符
  const normalized = content.replace(/\r\n?/g, '\n');
  const match = normalized.match(/^---\n([\s\S]*?)\n---/);
  if (!match) return {};
  const fm = {};
  const lines = match[1].split('\n');
  let currentKey = null;
  let multiLine = [];

  for (const line of lines) {
    if (/^[a-zA-Z_-]+:$/.test(line)) {
      if (currentKey) fm[currentKey] = multiLine.join('\n').trim();
      currentKey = line.replace(/:$/, '');
      multiLine = [];
    } else if (line.startsWith('    ') || line.startsWith('\t')) {
      multiLine.push(line.replace(/^[ ]{2,4}/, ''));
    } else if (line.match(/^  /)) {
      multiLine.push(line.replace(/^  /, ''));
    } else if (line.includes(':')) {
      const [key, ...vals] = line.split(':');
      fm[key.trim()] = vals.join(':').trim();
    }
  }
  if (currentKey) fm[currentKey] = multiLine.join('\n').trim();
  return fm;
}

// 清理描述：去掉 Markdown 链接，截断到 maxLen 字符
function cleanDesc(desc, maxLen = 100) {
  if (!desc || desc === '---' || desc === '>' || desc === '|') return '';
  return desc
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')   // 去掉 [text](url)
    .replace(/\*\*([^*]+)\*\*/g, '$1')           // 去掉 **bold**
    .replace(/\*([^*]+)\*/g, '$1')               // 去掉 *italic*
    .replace(/`([^`]+)`/g, '$1')                 // 去掉 `code`
    .trim()
    .slice(0, maxLen);
}

// ========== 扫描所有 Skill ==========

function scanSkills() {
  const dirs = fs.readdirSync(SKILLS_DIR).filter(d =>
    fs.statSync(path.join(SKILLS_DIR, d)).isDirectory() &&
    fs.existsSync(path.join(SKILLS_DIR, d, 'SKILL.md'))
  );

  const skills = {};
  for (const dir of dirs) {
    const mdPath = path.join(SKILLS_DIR, dir, 'SKILL.md');
    const raw = fs.readFileSync(mdPath, 'utf8');
    const fm = parseFrontmatter(raw);

    // 名称：优先用 frontmatter name，否则用目录名
    const name = (fm.name && fm.name !== '---' && fm.name !== '>') ? fm.name.trim() : dir;

    // 描述：优先使用 DESC_MAP 中的中文描述兜底
    const desc = DESC_MAP[dir] || cleanDesc(fm.description || '');

    // 分类：优先用 metadata.category，兜底用目录映射
    let cat = DEFAULT_CATEGORY;
    if (fm.metadata) {
      const meta = parseFrontmatter('---\n' + fm.metadata + '\n---');
      if (meta.category && meta.category.trim() && meta.category !== '其他') {
        cat = meta.category.trim();
      }
    }
    if (cat === DEFAULT_CATEGORY && DIR_CATEGORY_FALLBACK[dir]) {
      cat = DIR_CATEGORY_FALLBACK[dir];
    }

    // 跳过无意义的 placeholder skill
    if (!desc || name === '---' || name === '>') continue;

    skills[dir] = { name, desc, dir, cat };
  }
  return skills;
}

// ========== HTML 生成 ==========

function generateHTML(skills) {
  // 按分类分组
  const catMap = {};
  for (const s of Object.values(skills)) {
    if (!catMap[s.cat]) catMap[s.cat] = [];
    catMap[s.cat].push(s);
  }

  // 排序：固定分类放前面，其余按名称排序
  const allCats = Object.keys(catMap).sort((a, b) => {
    const ai = CATEGORY_ORDER.indexOf(a);
    const bi = CATEGORY_ORDER.indexOf(b);
    if (ai !== -1 && bi !== -1) return ai - bi;
    if (ai !== -1) return -1;
    if (bi !== -1) return 1;
    return a.localeCompare(b, 'zh');
  });

  const navItems = allCats.map(cat => {
    const count = catMap[cat].length;
    const id = 'cat-' + cat;
    return `<li><a href="#${id}" data-cat="${cat}"><span class="dot"></span>${cat}<span class="count">${count}</span></a></li>`;
  }).join('\n');

  const catSections = allCats.map((cat, ci) => {
    const items = catMap[cat].map((s, i) => {
      const num = String(i + 1).padStart(2, '0');
      return `<div class="card" style="transition-delay:${(i * 0.05).toFixed(2)}s"><div class="card-num">${num}</div><h3>${s.name}</h3><p class="desc">${s.desc}</p></div>`;
    }).join('\n');
    const id = 'cat-' + cat;
    return `
    <section id="${id}" class="cat-section visible">
      <div class="cat-header">
        <div class="cat-title">${cat}</div>
        <div class="cat-line"></div>
        <div class="cat-count">${catMap[cat].length} skill${catMap[cat].length > 1 ? 's' : ''}</div>
      </div>
      <div class="cards">${items}</div>
    </section>`;
  }).join('\n');

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>自定义技能一览</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&family=DM+Sans:wght@300;400;500&display=swap');

:root {
  --bg: #FAF7F2;
  --ink: #1A1A1A;
  --red: #C53D43;
  --gold: #C9A96E;
  --muted: #8A8A8A;
  --card-bg: #FFFFFF;
  --border: #E8E2D9;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'DM Sans', sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.7;
  min-height: 100vh;
  overflow-x: hidden;
}

/* ── Header ─────────────────────────────────────────── */
header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: var(--ink);
  color: var(--bg);
  padding: 0 48px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 72px;
  border-bottom: 3px solid var(--red);
}

header .title {
  font-family: 'Noto Serif SC', serif;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

header .title span { color: var(--red); }

.search-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  position: relative;
}

.search-wrap svg {
  position: absolute;
  left: 12px;
  opacity: 0.5;
  pointer-events: none;
}

#search {
  width: 260px;
  padding: 9px 14px 9px 38px;
  border: 1px solid rgba(250,247,242,0.2);
  border-radius: 6px;
  background: rgba(250,247,242,0.08);
  color: var(--bg);
  font-family: 'DM Sans', sans-serif;
  font-size: 13px;
  transition: all 0.25s;
  outline: none;
}

#search::placeholder { color: rgba(250,247,242,0.4); }
#search:focus { border-color: var(--red); background: rgba(250,247,242,0.12); }

/* ── Layout ─────────────────────────────────────────── */
.layout { display: flex; min-height: calc(100vh - 72px); }

/* ── Sidebar ────────────────────────────────────────── */
.sidebar {
  flex: 0 0 220px;
  padding: 48px 32px;
  position: sticky;
  top: 72px;
  height: fit-content;
  align-self: flex-start;
}

.sidebar-label {
  font-family: 'Noto Serif SC', serif;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.2em;
  color: var(--muted);
  text-transform: uppercase;
  margin-bottom: 20px;
}

.cat-nav { list-style: none; }

.cat-nav li { margin-bottom: 6px; }

.cat-nav a {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: var(--ink);
  font-size: 14px;
  font-weight: 400;
  padding: 8px 12px;
  border-radius: 6px;
  border-left: 3px solid transparent;
  transition: all 0.2s;
  opacity: 0.6;
}

.cat-nav a .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--muted);
  flex-shrink: 0;
  transition: all 0.2s;
}

.cat-nav a:hover {
  opacity: 1;
  border-left-color: var(--gold);
  background: rgba(201,169,110,0.08);
}

.cat-nav a.active {
  opacity: 1;
  font-weight: 500;
  border-left-color: var(--red);
  background: rgba(197,61,67,0.06);
}

.cat-nav a.active .dot {
  background: var(--red);
  transform: scale(1.4);
}

.cat-nav .count {
  margin-left: auto;
  font-size: 11px;
  color: var(--muted);
  background: var(--border);
  padding: 1px 7px;
  border-radius: 10px;
}

/* ── Main ───────────────────────────────────────────── */
main {
  flex: 1;
  padding: 48px 56px 80px 24px;
  min-width: 0;
}

/* ── Category Section ───────────────────────────────── */
.cat-section {
  margin-bottom: 72px;
  opacity: 0;
  transform: translateY(24px);
  transition: opacity 0.5s ease, transform 0.5s ease;
}

.cat-section.visible {
  opacity: 1;
  transform: translateY(0);
}

.cat-header {
  display: flex;
  align-items: baseline;
  gap: 16px;
  margin-bottom: 32px;
}

.cat-title {
  font-family: 'Noto Serif SC', serif;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.25em;
  color: var(--ink);
  text-transform: uppercase;
}

.cat-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(to right, var(--border), transparent);
}

.cat-count {
  font-size: 11px;
  color: var(--muted);
}

/* ── Cards Grid ─────────────────────────────────────── */
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
}

.card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 24px;
  position: relative;
  overflow: hidden;
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1),
              box-shadow 0.3s ease,
              border-color 0.3s ease;
  cursor: default;
  opacity: 0;
  transform: translateY(16px);
}

.card.show {
  opacity: 1;
  transform: translateY(0);
}

.card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--red);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.3s ease;
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(26,26,26,0.1);
  border-color: rgba(197,61,67,0.3);
}

.card:hover::before { transform: scaleX(1); }

.card-num {
  font-family: 'Noto Serif SC', serif;
  font-size: 10px;
  color: var(--red);
  font-weight: 700;
  letter-spacing: 0.1em;
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.card-num::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--border);
}

.card h3 {
  font-family: 'Noto Serif SC', serif;
  font-size: 16px;
  font-weight: 600;
  color: var(--ink);
  margin-bottom: 10px;
  letter-spacing: 0.02em;
  line-height: 1.4;
}

.card .desc {
  font-size: 13px;
  color: #5A5A5A;
  line-height: 1.8;
}

/* ── Footer ─────────────────────────────────────────── */
.footer {
  text-align: center;
  padding: 32px;
  font-size: 12px;
  color: var(--muted);
  border-top: 1px solid var(--border);
  margin-top: 40px;
}

.footer span { color: var(--red); }

/* ── No Result ──────────────────────────────────────── */
#no-result {
  display: none;
  text-align: center;
  padding: 80px 0;
  font-size: 14px;
  color: var(--muted);
}

#no-result .icon { font-size: 40px; margin-bottom: 16px; opacity: 0.3; }

/* ── Responsive ─────────────────────────────────────── */
@media (max-width: 700px) {
  header { padding: 0 20px; }
  .layout { flex-direction: column; }
  .sidebar { flex: none; padding: 24px 20px; position: static; }
  main { padding: 24px 20px 60px; }
  .cards { grid-template-columns: 1fr; }
  #search { width: 180px; }
}
</style>
</head>
<body>

<header>
  <div class="title">技<span>能</span>画谱</div>
  <div class="search-wrap">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
    </svg>
    <input id="search" type="text" placeholder="搜索技能…" autocomplete="off">
  </div>
</header>

<div class="layout">
  <aside class="sidebar">
    <div class="sidebar-label">Categories</div>
    <ul class="cat-nav" id="catNav">${navItems}</ul>
  </aside>

  <main>
    <div id="no-result">
      <div class="icon">🔍</div>
      <p>未找到匹配技能</p>
    </div>
    ${catSections}
  </main>
</div>

<script>
(function() {
  // Card stagger on load
  const cards = document.querySelectorAll('.card');
  cards.forEach((card, i) => {
    setTimeout(() => card.classList.add('show'), 80 + i * 70);
  });

  // Section reveal on scroll
  const sections = document.querySelectorAll('.cat-section');
  const sectionObs = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) entry.target.classList.add('visible');
    });
  }, { threshold: 0.1 });
  sections.forEach(s => sectionObs.observe(s));

  // Nav active state on scroll
  const navLinks = document.querySelectorAll('.cat-nav a');
  const sectionEls = document.querySelectorAll('.cat-section');
  const navObs = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        navLinks.forEach(n => n.classList.remove('active'));
        const active = document.querySelector('.cat-nav a[data-cat="' + entry.target.id.replace('cat-','') + '"]');
        if (active) active.classList.add('active');
      }
    });
  }, { rootMargin: '-30% 0px -60% 0px' });
  sectionEls.forEach(s => navObs.observe(s));

  // Nav click → smooth scroll
  navLinks.forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      const target = document.getElementById('cat-' + link.dataset.cat);
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  // Search filter
  const searchInput = document.getElementById('search');
  const noResult = document.getElementById('no-result');

  searchInput.addEventListener('input', () => {
    const kw = searchInput.value.trim().toLowerCase();
    let visible = 0;
    cards.forEach(card => {
      const text = card.textContent.toLowerCase();
      const show = !kw || text.includes(kw);
      card.style.display = show ? '' : 'none';
      if (show) visible++;
    });
    sectionEls.forEach(sec => {
      const hasVisible = [...sec.querySelectorAll('.card')].some(c => c.style.display !== '');
      sec.style.display = hasVisible ? '' : 'none';
    });
    noResult.style.display = visible === 0 ? 'block' : 'none';
  });
})();
</script>

</body>
</html>`;
}

// ========== 主流程 ==========

const skills = scanSkills();
const html = generateHTML(skills);
fs.writeFileSync(OUTPUT_FILE, html, 'utf8');
console.log(`✅ 已生成: ${OUTPUT_FILE}`);
console.log(`共扫描 ${Object.keys(skills).length} 个技能`);
