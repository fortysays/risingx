// Converts zh-Hant (Taiwan) strings to zh-Hans (mainland wording). Reads/writes JSON via argv paths.
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire('/home/claude/rx-web/package.json');
const OpenCC = require('opencc-js');
const conv = OpenCC.Converter({ from: 'twp', to: 'cn' });
const fixes = [[/停利/g, '止盈'], [/停損/g, '止损'], [/网域/g, '域名'], [/短影音/g, '短视频'], [/影音/g, '视频'],
  [/模拟盘/g, '模拟盘'], [/QR Code/g, '二维码'], [/资料/g, '资料'], [/讯号/g, '信号'], [/合作伙伴/g, '合作伙伴'],
  [/简报/g, '演示文稿'], [/帐号/g, '账号'], [/帐户/g, '账户'], [/后台/g, '后台'], [/储存/g, '保存'], [/徽章/g, '徽章'],
  [/扫码/g, '扫码'], [/网页/g, '网页'], [/台北/g, '台北'], [/软体/g, '软件'], [/演算法/g, '算法'], [/伺服器/g, '服务器']];
const walk = (v) => {
  if (typeof v === 'string') { let s = conv(v); for (const [a, b] of fixes) s = s.replace(a, b); return s; }
  if (Array.isArray(v)) return v.map(walk);
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, walk(x)]));
  return v;
};
const src = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
fs.writeFileSync(process.argv[3], JSON.stringify(walk(src)));
