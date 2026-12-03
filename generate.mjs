#!/usr/bin/env node
/**
 * 扫描 templates/ → 生成 templates.json 与 templates.js
 * 用法:  node generate.mjs [--force]
 * 规则:  templates/<slug>/meta.json + deck.pptx + slides/
 *        没有 slides 时自动调用 LibreOffice 转 PDF、再转 PNG（需要 soffice + pdftoppm）
 */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const TPL_ROOT = path.join(ROOT, 'templates');
const IMG_EXT = new Set(['.png', '.jpg', '.jpeg', '.webp', '.svg', '.gif']);
const FORCE = process.argv.includes('--force');

const which = (name) => {
  try {
    execFileSync(process.platform === 'win32' ? 'where' : 'which', [name], { stdio: 'pipe' });
    return true;
  } catch { return false; }
};

const SOFFICE = process.env.SOFFICE || (which('soffice') ? 'soffice' : (which('libreoffice') ? 'libreoffice' : null));
const PDFTOPPM = which('pdftoppm');

function toImages(deck, outDir, maxPages) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pptgen-'));
  const profile = 'file:///' + path.join(tmp, 'profile').replace(/\\/g, '/');
  try {
    execFileSync(SOFFICE, [
      '--headless', '--norestore',
      '-env:UserInstallation=' + profile,
      '--convert-to', 'pdf', '--outdir', tmp, deck,
    ], { stdio: 'pipe', timeout: 120000 });

    const pdf = path.join(tmp, path.basename(deck).replace(/\.pptx?$/i, '.pdf'));
    if (!fs.existsSync(pdf)) throw new Error('PDF 未生成，可能是文件损坏或字体缺失');

    if (!PDFTOPPM) throw new Error('缺少 pdftoppm（poppler），无法把 PDF 转成图片');
    execFileSync(PDFTOPPM, [
      '-png', '-r', '96', '-f', '1', '-l', String(maxPages),
      pdf, path.join(outDir, 's'),
    ], { stdio: 'pipe', timeout: 120000 });

    // pdftoppm 输出 s-1.png / s-01.png，统一成 s1.png
    for (const f of fs.readdirSync(outDir)) {
      const m = /^s-0*(\d+)\.png$/i.exec(f);
      if (m) fs.renameSync(path.join(outDir, f), path.join(outDir, 's' + m[1] + '.png'));
    }
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

const byNumber = (a, b) => a.localeCompare(b, 'en', { numeric: true });

if (!fs.existsSync(TPL_ROOT)) {
  console.error('找不到 templates/ 目录');
  process.exit(1);
}

const out = [];
const problems = [];

for (const slug of fs.readdirSync(TPL_ROOT).sort()) {
  const dir = path.join(TPL_ROOT, slug);
  if (!fs.statSync(dir).isDirectory()) continue;

  const metaPath = path.join(dir, 'meta.json');
  if (!fs.existsSync(metaPath)) { problems.push(slug + ': 缺少 meta.json，已跳过'); continue; }

  let meta;
  try {
    meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
  } catch (e) {
    problems.push(slug + ': meta.json 不是合法 JSON — ' + e.message);
    continue;
  }

  const deck = fs.readdirSync(dir).find((f) => /\.pptx?$/i.test(f) && !f.startsWith('~$'));
  if (!deck) { problems.push(slug + ': 没有找到 .pptx，已跳过'); continue; }

  const slidesDir = path.join(dir, 'slides');
  let files = fs.existsSync(slidesDir)
    ? fs.readdirSync(slidesDir).filter((f) => IMG_EXT.has(path.extname(f).toLowerCase())).sort(byNumber)
    : [];

  if (files.length === 0 || FORCE) {
    if (!SOFFICE) {
      problems.push(slug + ': 预览图不存在，且本机没有 LibreOffice，已跳过（装好 soffice 后重跑）');
      continue;
    }
    fs.mkdirSync(slidesDir, { recursive: true });
    console.log('  转图 ' + slug + ' ...');
    try {
      toImages(path.join(dir, deck), slidesDir, Number(meta.maxSlides) || 6);
      files = fs.readdirSync(slidesDir).filter((f) => IMG_EXT.has(path.extname(f).toLowerCase())).sort(byNumber);
    } catch (e) {
      problems.push(slug + ': 转图失败 — ' + e.message);
      continue;
    }
  }

  if (files.length === 0) { problems.push(slug + ': 没有可用预览图，已跳过'); continue; }

  const rel = (p) => p.split(path.sep).join('/');
  out.push({
    slug,
    title: meta.title || slug,
    category: meta.category || '未分类',
    tags: Array.isArray(meta.tags) ? meta.tags : [],
    themeColor: meta.themeColor || '#2563eb',
    description: meta.description || '',
    pages: Number(meta.pages) || files.length,
    cover: rel(path.join('templates', slug, 'slides', files[0])),
    slides: files.map((f) => rel(path.join('templates', slug, 'slides', f))),
    file: rel(path.join('templates', slug, deck)),
    createdAt: meta.createdAt || '',
    downloads: Number(meta.downloads) || 0,
  });
}

fs.writeFileSync(path.join(ROOT, 'templates.json'), JSON.stringify(out, null, 2));
fs.writeFileSync(
  path.join(ROOT, 'templates.js'),
  '/* 由 generate.mjs 自动生成，请勿手改 */\nwindow.TEMPLATES = ' + JSON.stringify(out, null, 2) + ';\n'
);

console.log('✓ 已收录 ' + out.length + ' 套模板 → templates.json / templates.js');
if (problems.length) {
  console.log('\n以下条目未收录：');
  for (const p of problems) console.log('  - ' + p);
}
