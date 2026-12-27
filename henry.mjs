import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
import { parseArgs } from 'node:util'

export const voice = 'G7hYRdg2L7YRMnIuBwxY'
export const model = 'eleven_v4'
const endpoint = 'https://api.elevenlabs.io/v1/text-to-speech/' + voice + '?output_format=mp3_44100_128'

export function chunks(text, limit = 800) {
  if (!Number.isInteger(limit) || limit < 1) throw Error('Choose a positive integer')
  const chars = Array.from(text.trim())
  if (!chars.length) throw Error('Empty script')
  const parts = []
  let start = 0
  while (start < chars.length) {
    let stop = Math.min(start + limit, chars.length)
    if (stop < chars.length) {
      search: for (const marks of ['。！？!?\n', '，、；：,; ']) {
        for (let i = stop - 1; i >= start; i--) {
          if (marks.includes(chars[i])) {
            stop = i + 1
            break search
          }
        }
      }
    }
    const part = chars.slice(start, stop).join('').trim()
    if (part) parts.push(part)
    start = stop
  }
  return parts
}

export async function synthesize(text, key, send = fetch) {
  const response = await send(endpoint, {
    method: 'POST', redirect: 'error', signal: AbortSignal.timeout(90000),
    headers: { 'xi-api-key': key, 'Content-Type': 'application/json', Accept: 'audio/mpeg' },
    body: JSON.stringify({ text, model_id: model })
  }).catch(() => { throw Error('Request failed') })
  if (response.status !== 200) throw Error('ElevenLabs HTTP ' + response.status)
  if (response.headers.get('content-type')?.split(';')[0].trim() !== 'audio/mpeg') {
    throw Error('Expected MP3 audio')
  }
  const audio = Buffer.from(await response.arrayBuffer())
  if (!audio.length) throw Error('Empty audio')
  return audio
}

async function main() {
  const { positionals, values } = parseArgs({
    allowPositionals: true,
    options: {
      generate: { type: 'boolean', default: false },
      out: { type: 'string', default: 'output' },
      limit: { type: 'string', default: '800' }
    }
  })
  if (positionals.length !== 1 || Number(values.limit) > 800) {
    throw Error('Usage: node henry.mjs FILE [--limit 1..800] [--generate] [--out NEW_DIRECTORY]')
  }
  const text = new TextDecoder('utf-8', { fatal: true }).decode(await readFile(positionals[0]))
  const parts = chunks(text.replaceAll(/\r\n?/g, '\n'), Number(values.limit))
  const count = parts.reduce((n, part) => n + Array.from(part).length, 0)
  console.log(parts.length + ' request(s) / ' + count + ' characters / ' + model)
  if (!values.generate) {
    parts.forEach((part, i) => console.log('[' + (i + 1) + '] ' + part))
    return
  }
  const key = process.env.ELEVENLABS_API_KEY?.trim()
  if (!key) throw Error('Set ELEVENLABS_API_KEY')
  await mkdir(values.out)
  for (const [i, part] of parts.entries()) {
    const audio = await synthesize(part, key)
    const path = join(values.out, String(i + 1).padStart(4, '0') + '.mp3')
    await writeFile(path, audio, { flag: 'wx' })
    console.log(path)
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch(err => {
    console.error('Stopped. ' + err.message)
    process.exitCode = 1
  })
}
