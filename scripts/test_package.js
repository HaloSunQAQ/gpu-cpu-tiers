'use strict';

const assert = require('node:assert');
const { entries, tiers, find, level, tierOf, formatScore } = require('../lib/index');

assert.ok(entries.length > 900, `entries 太少：${entries.length}`);
assert.ok(tiers.length === 7, '色标应为 7 档');

const cpu = level('14900K');
assert.ok(cpu, '应能查到 i9-14900K');
assert.strictEqual(cpu.name, 'i9-14900');
assert.ok(cpu.tier && cpu.tier.label === '旗舰', 'i9-14900 应在旗舰档');
assert.ok(/桌面 CPU 第 \d+ \/ \d+/.test(cpu.explanation), '桌面 CPU 应有排名说明');

const soc = level('骁龙 8 Elite');
assert.ok(soc, '应能查到骁龙 8 Elite');
assert.ok(soc.rank.ruler === 'cpu', '手机 SoC 应与 CPU 同尺子');
assert.ok(/≈ 桌面 /.test(soc.explanation), '手机 SoC 应给出桌面等效');

const gpu = level('RTX 5070 Ti');
assert.ok(gpu && gpu.name === 'RTX 5070', 'RTX 5070 Ti 应落到 RTX 5070 家族');
assert.ok(gpu.variants.some((v) => v.label === 'Ti'), '应带 Ti 变体');

assert.strictEqual(tierOf(32000).label, '旗舰');
assert.strictEqual(tierOf(999).label, '入门');
assert.strictEqual(formatScore(14900), '14,900');
assert.ok(find('不存在的型号').length === 0, '无效查询应返回空数组');

console.log(`ok · ${entries.length} 个型号 · ${tiers.length} 档色标`);
