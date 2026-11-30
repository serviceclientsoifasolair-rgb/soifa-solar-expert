// Rendu Remotion avec le Chromium local (pas de téléchargement) : node render.mjs <CompositionId> <sortie.mp4> ['{"annonce":"..."}']
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
const [id = 'IntroMarque-9x16', out = 'out/intro.mp4', props = '{}'] = process.argv.slice(2);
const CHROME = process.env.REMOTION_CHROME || '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.jsx')});
const inputProps = JSON.parse(props);
const composition = await selectComposition({serveUrl, id, inputProps, browserExecutable: CHROME});
await renderMedia({composition, serveUrl, codec: 'h264', outputLocation: out + '.tmp.mp4', inputProps, browserExecutable: CHROME, crf: 18, concurrency: 4, pixelFormat: 'yuv420p',
  chromiumOptions: {gl: 'swangle'}});
// normalisation yuv420p (compatibilité réseaux sociaux)
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', out + '.tmp.mp4', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out]);
fs.unlinkSync(out + '.tmp.mp4');
console.log('OK', out);
