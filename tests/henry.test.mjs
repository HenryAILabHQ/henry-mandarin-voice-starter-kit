import test from 'node:test'
import assert from 'node:assert/strict'
import { chunks, synthesize, voice } from '../henry.mjs'

test('sentence first', () => {
  assert.deepEqual(chunks('甲。乙，丙丁', 4), ['甲。', '乙，丙丁'])
})
test('long script with Unicode', () => {
  const text = '甲😀乙'.repeat(1200)
  const parts = chunks(text)
  assert.equal(parts.join(''), text)
  assert.ok(parts.every(x => Array.from(x).length <= 800))
})
test('invalid inputs', () => {
  assert.throws(() => chunks(' \n'))
  assert.throws(() => chunks('你好', 0))
})
test('request and audio', async () => {
  const out = await synthesize('中文', 'dummy', async (url, opts) => {
    assert.ok(url.includes(voice))
    assert.equal(opts.redirect, 'error')
    assert.equal(opts.headers['xi-api-key'], 'dummy')
    assert.deepEqual(JSON.parse(opts.body), {text: '中文', model_id: 'eleven_v4'})
    return new Response('ID3sample', { headers: {'Content-Type':'audio/mpeg'} })
  })
  assert.equal(out.toString(), 'ID3sample')
})
test('no retry', async () => {
  let n = 0
  await assert.rejects(synthesize('中文', 'dummy', async () => {
    n++
    return new Response(null, {status:429})
  }), /429/)
  assert.equal(n, 1)
})
test('reject non-audio and empty responses', async () => {
  await assert.rejects(synthesize('中文','dummy', async () => new Response('error')), /MP3/)
  await assert.rejects(synthesize('中文','dummy', async () =>
    new Response('', {headers:{'Content-Type':'audio/mpeg'}})), /Empty/)
})
