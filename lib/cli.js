#!/usr/bin/env node
'use strict';

const { find, level, format, entries, formatScore } = require('./index');

const HELP = `gpu-cpu-tiers —— 查处理器是什么水平

用法
  npx gpu-cpu-tiers <型号>
  npx gpu-cpu-tiers <型号> --json
  npx gpu-cpu-tiers --list

示例
  npx gpu-cpu-tiers 14900K
  npx gpu-cpu-tiers "RTX 5070 Ti"
  npx gpu-cpu-tiers 骁龙8elite
  npx gpu-cpu-tiers PS5

说明
  CPU 用 Cinebench R23 多核，GPU 用 3DMark Time Spy，
  手机 SoC 为 Geekbench 6 多核 ×0.95 的 R23 等效分，游戏机为等效 Time Spy。
  数据版本：${new Date().getFullYear()} 版档位表；详见 https://github.com/HaloSunQAQ/gpu-cpu-tiers
`;

function main(argv) {
  const flags = new Set(argv.filter((a) => a.startsWith('-')));
  const words = argv.filter((a) => !a.startsWith('-'));
  const json = flags.has('--json');

  if (flags.has('-h') || flags.has('--help') || (!words.length && !flags.has('--list'))) {
    process.stdout.write(HELP);
    return words.length || flags.has('--help') ? 0 : 1;
  }

  if (flags.has('--list')) {
    const sorted = entries.slice().sort((a, b) => (b.best || -1) - (a.best || -1));
    process.stdout.write(sorted.map((e) =>
      `${formatScore(e.score).padStart(9)}  ${e.name}  ·  ${e.platform}`
    ).join('\n') + `\n\n共 ${sorted.length} 个型号\n`);
    return 0;
  }

  const query = words.join(' ');
  const matches = find(query, { limit: 5 });
  if (!matches.length) {
    process.stderr.write(`没有找到「${query}」。\n试试只输入数字（如 13900），或厂商 + 系列（如 骁龙 8、RTX 50）。\n`);
    return 1;
  }

  if (json) {
    const payload = matches.map((m) => level(m.name));
    process.stdout.write(JSON.stringify(payload.length === 1 ? payload[0] : payload, null, 2) + '\n');
    return 0;
  }

  const blocks = matches.map((m) => format(level(m.name)));
  process.stdout.write(blocks.join('\n\n') + '\n');
  if (matches.length > 1) {
    process.stdout.write(`\n（共 ${matches.length} 个匹配，已按匹配度排序）\n`);
  }
  return 0;
}

process.exitCode = main(process.argv.slice(2));
